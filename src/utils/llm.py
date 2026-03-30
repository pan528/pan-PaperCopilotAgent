from __future__ import annotations

import os


class LLMClient:
    """Best-effort wrapper around OpenAI with a deterministic fallback."""

    def __init__(self) -> None:
        self.model = os.getenv("OPENAI_MODEL", "replace_with_your_model")
        self.client = None
        api_key = os.getenv("OPENAI_API_KEY")
        if api_key:
            try:
                from openai import OpenAI

                self.client = OpenAI(api_key=api_key)
            except Exception:
                self.client = None

    def complete(self, system_prompt: str, user_prompt: str, fallback: str) -> str:
        if self.client is None:
            return fallback
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                temperature=0.3,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
            )
            message = response.choices[0].message.content
            if isinstance(message, str):
                return message.strip() or fallback
            return fallback
        except Exception:
            return fallback
