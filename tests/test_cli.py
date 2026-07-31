from pathlib import Path

import pytest
from typer.testing import CliRunner

from meimeiai.cli import app, candidate_env_files


def test_cli_version_option() -> None:
    runner = CliRunner()

    result = runner.invoke(app, ["--version"])

    assert result.exit_code == 0
    assert result.stdout.strip()


def test_candidate_env_files_prefers_cwd_in_development(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.setattr("meimeiai.cli.sys.frozen", False, raising=False)
    monkeypatch.setattr("meimeiai.cli.sys.argv", [str(tmp_path / "bin" / "meimeiai")])
    monkeypatch.setattr("meimeiai.cli.Path.cwd", lambda: tmp_path)

    candidates = candidate_env_files()

    assert candidates[0] == tmp_path / ".env"
    assert candidates[1] == (tmp_path / "bin" / ".env")


def test_candidate_env_files_prefers_executable_dir_when_frozen(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    executable = tmp_path / "MeimeiAI.app" / "Contents" / "MacOS" / "meimeiai"
    monkeypatch.setattr("meimeiai.cli.sys.frozen", True, raising=False)
    monkeypatch.setattr("meimeiai.cli.sys.executable", str(executable))

    candidates = candidate_env_files()

    assert candidates == [executable.parent / ".env"]