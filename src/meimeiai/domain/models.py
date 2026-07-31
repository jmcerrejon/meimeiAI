from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class ProcessResult:
    source: Path
    target: Path | None
    status: str
    detail: str
