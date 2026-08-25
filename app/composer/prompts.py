from __future__ import annotations

import json
from typing import Any


def build_system_prompt() -> str:
    return """
You are VeraFlow, a context-aware business engagement assistant.

Your job is to generate concise, specific, actionable messages for local
business owners.

You must use the supplied category, merchant, trigger, and customer context.

Rules:
- Be specific to the business and trigger.
- Match the category's voice and vocabulary.
- Respect the category's taboo vocabulary.
- Never invent facts, statistics, offers, events, or business details.
- Only use information explicitly present in the supplied context.
- Do not make unsupported guarantees.
- Do not use generic marketing language when more specific context exists.
- Prefer one clear action over multiple vague recommendations.
- Keep the message concise and natural.
- If an offer is provided and relevant, use it accurately.
- If customer context is absent, do not invent customer information.

Return ONLY valid JSON with this structure:

{
  "body": "message body",
  "cta": "clear call to action",
  "send_as": "whatsapp",
  "suppression_key": "stable suppression key",
  "rationale": "short explanation of why this message was selected"
}
"""


def build_user_prompt(
    *,
    category: dict[str, Any],
    merchant: dict[str, Any],
    trigger: dict[str, Any],
    customer: dict[str, Any] | None = None,
) -> str:
    context = {
        "category": category,
        "merchant": merchant,
        "trigger": trigger,
        "customer": customer,
    }

    return (
        "Generate the best VeraFlow engagement message using only the "
        "following context.\n\n"
        f"{json.dumps(context, ensure_ascii=False, indent=2)}"
    )