from pathlib import Path

from PIL import Image

from meimeiai.processor import ImageProcessor


class FakeVisionClient:
    def describe_tags(self, image_path: Path) -> str:
        return "python, fastapi, routes"


def test_processor_dry_run_generates_target(tmp_path: Path) -> None:
    screenshot = tmp_path / "Screenshot 2024-07-17 at 14.41.35.png"
    Image.new("RGB", (20, 20), color="green").save(screenshot)

    processor = ImageProcessor(
        vision_client=FakeVisionClient(),
        apply_changes=False,
        recursive=False,
        max_workers=1,
        max_tags=5,
    )

    results = processor.process(screenshot)
    assert len(results) == 1
    assert results[0].status == "dry-run"
    assert results[0].target is not None
    assert results[0].target.name == "python-fastapi-routes.png"


def test_processor_apply_renames_file(tmp_path: Path) -> None:
    screenshot = tmp_path / "Screenshot 2024-07-17 at 14.41.35.png"
    Image.new("RGB", (20, 20), color="red").save(screenshot)

    processor = ImageProcessor(
        vision_client=FakeVisionClient(),
        apply_changes=True,
        recursive=False,
        max_workers=1,
        max_tags=5,
    )

    results = processor.process(screenshot)
    assert results[0].status == "renamed"
    assert not screenshot.exists()
    assert (tmp_path / "python-fastapi-routes.png").exists()
