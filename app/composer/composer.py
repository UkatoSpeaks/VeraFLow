from __future__ import annotations

import json
from typing import Any

from app.llm.client import MistralClient
from app.composer.prompts import (
    build_system_prompt,
    build_user_prompt,
)


class Composer:
    """
    Generates a context-aware engagement message using Mistral.
    """

    def __init__(self, llm_client: MistralClient | None = None) -> None:
        self.llm = llm_client or MistralClient()

    def compose(
        self,
        *,
        category: dict[str, Any],
        merchant: dict[str, Any],
        trigger: dict[str, Any],
        customer: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        system_prompt = build_system_prompt()

        user_prompt = build_user_prompt(
            category=category,
            merchant=merchant,
            trigger=trigger,
            customer=customer,
        )

        raw_response = self.llm.generate(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
        )

        return self._parse_response(raw_response)

    @staticmethod
    def _parse_response(raw_response: str) -> dict[str, Any]:
        text = raw_response.strip()

        # Handle accidental markdown fences from the model.
        if text.startswith("```"):
            lines = text.splitlines()

            if lines and lines[0].startswith("```"):
                lines = lines[1:]

            if lines and lines[-1].strip() == "```":
                lines = lines[:-1]

            text = "\n".join(lines).strip()

        try:
            result = json.loads(text)
        except json.JSONDecodeError as exc:
            raise ValueError(
                "Mistral returned invalid JSON"
            ) from exc

        if not isinstance(result, dict):
            raise ValueError(
                "Mistral response must be a JSON object"
            )

        return result