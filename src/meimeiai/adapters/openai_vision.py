from __future__ import annotations

import base64
import mimetypes
from pathlib import Path
from typing import Any

from openai import OpenAI

from meimeiai.domain.errors import VisionClientError


class VisionClient:
    def __init__(
        self,
        api_key: str,
        model: str,
        base_url: str | None = None,
        timeout: float = 60.0,
        client: Any | None = None,
    ) -> None:
        if client is not None:
            self._client = client
        elif base_url:
            self._client = OpenAI(api_key=api_key, base_url=base_url, timeout=timeout)
        else:
            self._client = OpenAI(api_key=api_key, timeout=timeout)
        self._model = model

    def describe_tags(self, image_path: Path) -> str:
        mime_type = mimetypes.guess_type(str(image_path))[0] or "image/png"
        encoded = base64.b64encode(image_path.read_bytes()).decode("utf-8")
        data_url = f"data:{mime_type};base64,{encoded}"
        prompt = (
            "Analyze this screenshot and return only a comma-separated list of 4 to 7 filename tags. "
            "Requirements: lowercase, concise, and specific; each tag must be 1 to 3 words. "
            "Do not assume a specific platform. Use what is actually visible in the image. "
            "Prioritize visual context and content in this order: platform/app (for example youtube, safari, github, vscode) when clear, "
            "content type (for example masterclass, presentation), main topic, and key slide phrase or question. "
            "If visible text is in Spanish, translate it to concise English tags. "
            "Avoid generic filler tags such as technology, software, innovation, digital. "
            "Return only tags separated by commas, with no explanation, numbering, or extra punctuation. "
            "If youtube is visible, include youtube as one tag; otherwise do not include it. "
            "Good style examples: youtube, ai generative, masterclass, how choose business case | "
            "vscode, python, fastapi, route handlers"
        )

        try:
            completion = self._client.chat.completions.create(
                model=self._model,
                temperature=0,
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": prompt},
                            {"type": "image_url", "image_url": {"url": data_url}},
                        ],
                    }
                ],
            )
        except Exception as error:
            raise VisionClientError(str(error)) from error

        content = completion.choices[0].message.content
        if not content:
            raise VisionClientError(f"No response content for {image_path}")

        return content.strip()
