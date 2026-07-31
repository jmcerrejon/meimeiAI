from __future__ import annotations

import sys
from pathlib import Path
from typing import Annotated

import typer
from dotenv import load_dotenv

from ._version import __version__
from .adapters.openai_vision import VisionClient
from .application.image_processor import ImageProcessor
from .config import Settings

app = typer.Typer(add_completion=False)


def candidate_env_files() -> list[Path]:
    candidates: list[Path] = []

    if getattr(sys, "frozen", False):
        candidates.append(Path(sys.executable).resolve().parent / ".env")
    else:
        candidates.append(Path.cwd() / ".env")
        candidates.append(Path(sys.argv[0]).resolve().parent / ".env")

    return list(dict.fromkeys(candidates))


def _load_environment() -> None:
    for env_file in candidate_env_files():
        if env_file.is_file():
            load_dotenv(env_file)
            return

    load_dotenv()


def _version_callback(value: bool) -> None:
    if value:
        typer.echo(__version__)
        raise typer.Exit()


@app.callback()
def callback(
    version: Annotated[
        bool,
        typer.Option("--version", callback=_version_callback, is_eager=True, help="Show version and exit"),
    ] = False,
) -> None:
    return None


@app.command()
def run(
    path: Annotated[Path, typer.Argument(exists=True, readable=True)],
    safe: Annotated[bool, typer.Option("--safe", help="Preview suggested names without renaming files")] = False,
    recursive: Annotated[bool, typer.Option("--recursive", help="Scan directories recursively")] = False,
    model: Annotated[str | None, typer.Option("--model", help="Vision model name")] = None,
    endpoint: Annotated[str | None, typer.Option("--endpoint", help="OpenAI-compatible base URL")] = None,
    api_key: Annotated[str | None, typer.Option("--api-key", help="API key override")] = None,
    max_workers: Annotated[int, typer.Option("--max-workers", min=1, max=32)] = 3,
    max_tags: Annotated[int, typer.Option("--max-tags", min=1, max=8)] = 5,
    timeout: Annotated[float, typer.Option("--timeout", min=1.0)] = 60.0,
) -> None:
    _load_environment()

    try:
        settings = Settings.from_environment(api_key=api_key, base_url=endpoint, model=model)
    except ValueError as error:
        typer.echo(f"❌ {error}")
        raise typer.Exit(code=1)

    client = VisionClient(
        api_key=settings.api_key,
        model=settings.model,
        base_url=settings.base_url,
        timeout=timeout,
    )
    processor = ImageProcessor(
        vision_client=client,
        apply_changes=not safe,
        recursive=recursive,
        max_workers=max_workers,
        max_tags=max_tags,
    )

    typer.echo("\n🖼️  Reading image(s), please wait... ✨\n")
    results = processor.process(path)
    if not results:
        typer.echo("No supported images found.\n")
        raise typer.Exit(code=0)

    stats = {
        "renamed": 0,
        "dry-run": 0,
        "skipped": 0,
        "errors": 0,
    }

    for result in results:
        target_display = str(result.target) if result.target else "-"
        match result.status:
            case "renamed" | "dry-run":
                icon = "✅"
            case "skipped":
                icon = "⚠️"
            case _:
                icon = "❌"

        typer.echo(f"{icon} [{result.status}] {result.source} -> {target_display} | {result.detail}")
        match result.status:
            case "renamed":
                stats["renamed"] += 1
            case "dry-run":
                stats["dry-run"] += 1
            case "skipped":
                stats["skipped"] += 1
            case _:
                stats["errors"] += 1

    typer.echo(
        "\n📝 Summary: "
        f"renamed={stats['renamed']} "
        f"dry-run={stats['dry-run']} "
        f"skipped={stats['skipped']} "
        f"errors={stats['errors']}\n"
    )
    if stats["errors"] == 0:
        if safe:
            typer.echo("🎉 All done! Safe mode kept files untouched while your shiny new names are ready to review 👀\n")
        else:
            typer.echo("🎉 All done! Your files now have fresh AI-powered names 🚀\n")
    else:
        typer.echo("⚠️ Finished with some hiccups. Check the error lines above and retry if needed.\n")

    if stats["errors"] > 0:
        raise typer.Exit(code=1)


def main() -> None:
    app()
