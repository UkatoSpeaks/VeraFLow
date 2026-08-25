from __future__ import annotations

from typing import Any


class TriggerRouter:
    """
    Deterministically maps incoming triggers to engagement strategies.
    """

    TRIGGER_MAP = {
        "rating_drop": {
            "strategy": "reputation_recovery",
            "channel": "whatsapp",
        },
        "review_spike": {
            "strategy": "review_engagement",
            "channel": "whatsapp",
        },
        "footfall_drop": {
            "strategy": "demand_recovery",
            "channel": "whatsapp",
        },
        "search_spike": {
            "strategy": "demand_capture",
            "channel": "whatsapp",
        },
        "competitor_change": {
            "strategy": "competitive_response",
            "channel": "whatsapp",
        },
        "seasonal_window": {
            "strategy": "seasonal_campaign",
            "channel": "whatsapp",
        },
        "offer_expiry": {
            "strategy": "offer_followup",
            "channel": "whatsapp",
        },
    }

    def route(
        self,
        trigger: dict[str, Any],
    ) -> dict[str, Any]:
        trigger_type = trigger.get("trigger_type")

        if not trigger_type:
            raise ValueError("trigger_type is required")

        route = self.TRIGGER_MAP.get(trigger_type)

        if route is None:
            raise ValueError(
                f"Unsupported trigger_type: {trigger_type}"
            )

        severity = trigger.get("severity", "medium")

        if severity not in {"low", "medium", "high"}:
            raise ValueError(
                "severity must be low, medium, or high"
            )

        return {
            "trigger_type": trigger_type,
            "strategy": route["strategy"],
            "priority": severity,
            "channel": route["channel"],
        }