from __future__ import annotations

from typing import Any


REQUIRED_FIELDS = {
    "body",
    "cta",
    "send_as",
    "suppression_key",
    "rationale",
}


class ValidationError(ValueError):
    pass


def validate_composed_message(
    message: dict[str, Any],
) -> dict[str, Any]:
    missing = REQUIRED_FIELDS - message.keys()

    if missing:
        raise ValidationError(
            f"Missing required fields: {sorted(missing)}"
        )

    for field in REQUIRED_FIELDS:
        if not isinstance(message[field], str):
            raise ValidationError(
                f"Field '{field}' must be a string"
            )

    if not message["body"].strip():
        raise ValidationError("body cannot be empty")

    if not message["cta"].strip():
        raise ValidationError("cta cannot be empty")

    if message["send_as"] not in {
        "whatsapp",
        "email",
        "push",
    }:
        raise ValidationError(
            "send_as must be whatsapp, email, or push"
        )

    return message