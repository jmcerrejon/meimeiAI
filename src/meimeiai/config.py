from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    api_key: str
    base_url: str | None
    model: str

    @classmethod
    def from_environment(
        cls,
        api_key: str | None = None,
        base_url: str | None = None,
        model: str | None = None,
    ) -> Settings:
        resolved_model = (model or os.getenv("OPENAI_MODEL") or "").strip()
        if not resolved_model:
            raise ValueError("Missing model configuration. Pass --model or set OPENAI_MODEL in .env.")

        return cls(
            api_key=api_key
            or os.getenv("OPENAI_API_KEY")
            or os.getenv("OPENAI_COMPAT_API_KEY")
            or "sk-no-key-required",
            base_url=base_url
            or os.getenv("OPENAI_BASE_URL")
            or os.getenv("OPENAI_API_BASE")
            or os.getenv("OPENAI_COMPAT_BASE_URL"),
            model=resolved_model,
        )
