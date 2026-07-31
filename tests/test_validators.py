from pathlib import Path

from PIL import Image

from meimeiai.validators import collect_image_paths, is_image_file


def test_is_image_file_true_for_real_image(tmp_path: Path) -> None:
    path = tmp_path / "sample.png"
    Image.new("RGB", (10, 10), color="white").save(path)
    assert is_image_file(path)


def test_is_image_file_false_for_text_file(tmp_path: Path) -> None:
    path = tmp_path / "not-image.png"
    path.write_text("hello", encoding="utf-8")
    assert not is_image_file(path)


def test_collect_image_paths_for_directory(tmp_path: Path) -> None:
    image_path = tmp_path / "a.png"
    text_path = tmp_path / "notes.txt"
    Image.new("RGB", (5, 5), color="blue").save(image_path)
    text_path.write_text("x", encoding="utf-8")

    items = collect_image_paths(tmp_path, recursive=False)
    assert items == [image_path]
