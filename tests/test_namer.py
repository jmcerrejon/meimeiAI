from pathlib import Path

from meimeiai.namer import build_target_name, normalize_tags, reserve_unique_target


def test_normalize_tags_deduplicates_and_limits() -> None:
    tags = normalize_tags("python, fastapi, routes, fastapi", max_tags=3)
    assert tags == ["python", "fastapi", "routes"]


def test_build_target_name_matches_expected_example() -> None:
    name = build_target_name(["python", "fastapi", "routes"], ".png")
    assert name == "python-fastapi-routes.png"


def test_reserve_unique_target_appends_suffix_for_collisions(tmp_path: Path) -> None:
    source = tmp_path / "Screenshot 2024-07-17 at 14.41.35.png"
    source.write_bytes(b"x")
    (tmp_path / "python-fastapi-routes.png").write_bytes(b"x")

    target = reserve_unique_target(source, "python-fastapi-routes.png", set())
    assert target.name == "python-fastapi-routes-2.png"
