from __future__ import annotations

from pathlib import Path
from typing import Protocol


class VisionTagProvider(Protocol):
    def describe_tags(self, image_path: Path) -> str: ...
