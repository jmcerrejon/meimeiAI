from pathlib import Path

import pytest

from meimeiai.vision_client import VisionClient, VisionClientError


class DummyMessage:
    def __init__(self, content: str | None) -> None:
        self.content = content


class DummyChoice:
    def __init__(self, content: str | None) -> None:
        self.message = DummyMessage(content)


class DummyCompletion:
    def __init__(self, content: str | None) -> None:
        self.choices = [DummyChoice(content)]


class DummyCompletions:
    def __init__(self, content: str | None = "python, fastapi, routes", fail: bool = False) -> None:
        self._content = content
        self._fail = fail

    def create(self, **kwargs: object) -> DummyCompletion:
        if self._fail:
            raise RuntimeError("boom")
        return DummyCompletion(self._content)


class DummyChat:
    def __init__(self, content: str | None = "python, fastapi, routes", fail: bool = False) -> None:
        self.completions = DummyCompletions(content=content, fail=fail)


class DummyOpenAI:
    def __init__(self, content: str | None = "python, fastapi, routes", fail: bool = False) -> None:
        self.chat = DummyChat(content=content, fail=fail)


def test_describe_tags_returns_content(tmp_path: Path) -> None:
    image_path = tmp_path / "a.png"
    image_path.write_bytes(b"fake")

    client = VisionClient(
        api_key="x",
        model="gpt-4o-mini",
        client=DummyOpenAI(content="python, fastapi, routes"),
    )

    assert client.describe_tags(image_path) == "python, fastapi, routes"


def test_describe_tags_raises_when_empty_content(tmp_path: Path) -> None:
    image_path = tmp_path / "a.png"
    image_path.write_bytes(b"fake")

    client = VisionClient(api_key="x", model="gpt-4o-mini", client=DummyOpenAI(content=None))

    with pytest.raises(VisionClientError):
        client.describe_tags(image_path)


def test_describe_tags_wraps_api_errors(tmp_path: Path) -> None:
    image_path = tmp_path / "a.png"
    image_path.write_bytes(b"fake")

    client = VisionClient(api_key="x", model="gpt-4o-mini", client=DummyOpenAI(fail=True))

    with pytest.raises(VisionClientError):
        client.describe_tags(image_path)
