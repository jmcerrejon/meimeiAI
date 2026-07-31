import pytest

from meimeiai.config import Settings


def test_settings_reads_model_from_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("OPENAI_MODEL", "vision-model")

    settings = Settings.from_environment()

    assert settings.model == "vision-model"


def test_settings_requires_model(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("OPENAI_MODEL", raising=False)

    with pytest.raises(ValueError, match="Missing model configuration"):
        Settings.from_environment()
