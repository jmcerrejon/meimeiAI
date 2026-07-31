from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Lock

from meimeiai.adapters.images import collect_image_paths, is_image_file
from meimeiai.domain.errors import VisionClientError
from meimeiai.domain.models import ProcessResult
from meimeiai.domain.naming import (
    build_target_name,
    normalize_tags,
    reserve_unique_target,
)
from meimeiai.domain.ports import VisionTagProvider


class ImageProcessor:
    def __init__(
        self,
        vision_client: VisionTagProvider,
        apply_changes: bool,
        recursive: bool,
        max_workers: int,
        max_tags: int,
    ) -> None:
        self._vision_client = vision_client
        self._apply_changes = apply_changes
        self._recursive = recursive
        self._max_workers = max_workers
        self._max_tags = max_tags
        self._reserved_targets: set[Path] = set()
        self._lock = Lock()

    def process(self, input_path: Path) -> list[ProcessResult]:
        image_paths = collect_image_paths(input_path, recursive=self._recursive)
        if not image_paths:
            return []

        with ThreadPoolExecutor(max_workers=self._max_workers) as executor:
            results = list(executor.map(self._process_single, image_paths))

        return sorted(results, key=lambda result: str(result.source))

    def _process_single(self, image_path: Path) -> ProcessResult:
        if not is_image_file(image_path):
            return ProcessResult(image_path, None, "skipped", "Not a valid image file")

        try:
            raw_tags = self._vision_client.describe_tags(image_path)
            candidate_name = build_target_name(
                normalize_tags(raw_tags, max_tags=self._max_tags),
                image_path.suffix,
            )

            with self._lock:
                target = reserve_unique_target(image_path, candidate_name, self._reserved_targets)
                if target == image_path:
                    return ProcessResult(image_path, target, "skipped", "Name already matches generated tags")
                if self._apply_changes:
                    image_path.rename(target)
                    return ProcessResult(image_path, target, "renamed", "Renamed successfully")

            return ProcessResult(image_path, target, "dry-run", "Preview only")
        except VisionClientError as error:
            return ProcessResult(image_path, None, "error", f"Vision API error: {error}")
        except OSError as error:
            return ProcessResult(image_path, None, "error", str(error))
