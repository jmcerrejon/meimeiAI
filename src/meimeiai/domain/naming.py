from __future__ import annotations

import re
from pathlib import Path

from slugify import slugify

MAX_FILENAME_CHARS = 120


def normalize_tags(raw_text: str, max_tags: int = 5) -> list[str]:
    chunks = re.split(r"[,\n;|]+", raw_text)
    tags: list[str] = []
    seen: set[str] = set()

    for chunk in chunks:
        value = slugify(chunk, lowercase=True)
        if not value or value in seen:
            continue
        seen.add(value)
        tags.append(value)
        if len(tags) >= max_tags:
            break

    return tags or ["image"]


def build_base_name(tags: list[str]) -> str:
    base_name = "-".join(tags)
    if len(base_name) <= MAX_FILENAME_CHARS:
        return base_name
    return base_name[:MAX_FILENAME_CHARS].rstrip("-") or "image"


def build_target_name(tags: list[str], suffix: str) -> str:
    return f"{build_base_name(tags)}{suffix.lower()}"


def reserve_unique_target(
    source_path: Path,
    candidate_name: str,
    reserved_targets: set[Path],
) -> Path:
    suffix = source_path.suffix.lower()
    candidate = source_path.with_name(candidate_name)

    if candidate == source_path:
        return candidate

    stem = candidate.stem
    counter = 2
    while candidate.exists() or candidate in reserved_targets:
        candidate = source_path.with_name(f"{stem}-{counter}{suffix}")
        counter += 1

    reserved_targets.add(candidate)
    return candidate
