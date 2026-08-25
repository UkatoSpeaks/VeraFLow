import pytest

from app.router.trigger_router import TriggerRouter


def test_rating_drop_routes_to_reputation_recovery():
    router = TriggerRouter()

    result = router.route(
        {
            "trigger_type": "rating_drop",
            "severity": "high",
        }
    )

    assert result["strategy"] == "reputation_recovery"
    assert result["priority"] == "high"
    assert result["channel"] == "whatsapp"


def test_footfall_drop_routes_to_demand_recovery():
    router = TriggerRouter()

    result = router.route(
        {
            "trigger_type": "footfall_drop",
            "severity": "medium",
        }
    )

    assert result["strategy"] == "demand_recovery"


def test_search_spike_routes_to_demand_capture():
    router = TriggerRouter()

    result = router.route(
        {
            "trigger_type": "search_spike",
            "severity": "low",
        }
    )

    assert result["strategy"] == "demand_capture"


def test_missing_trigger_type_is_rejected():
    router = TriggerRouter()

    with pytest.raises(ValueError, match="trigger_type is required"):
        router.route({})


def test_unknown_trigger_type_is_rejected():
    router = TriggerRouter()

    with pytest.raises(
        ValueError,
        match="Unsupported trigger_type",
    ):
        router.route(
            {
                "trigger_type": "something_random",
            }
        )


def test_invalid_severity_is_rejected():
    router = TriggerRouter()

    with pytest.raises(
        ValueError,
        match="severity must be low, medium, or high",
    ):
        router.route(
            {
                "trigger_type": "rating_drop",
                "severity": "critical",
            }
        )