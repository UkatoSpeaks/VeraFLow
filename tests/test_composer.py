from app.composer.composer import Composer
from app.composer.validator import (
    ValidationError,
    validate_composed_message,
)


class FakeLLM:
    def __init__(self, response: str) -> None:
        self.response = response

    def generate(
        self,
        system_prompt: str,
        user_prompt: str,
    ) -> str:
        return self.response


def test_composer_parses_valid_response():
    llm = FakeLLM(
        """
        {
            "body": "Hi Anurag, quick check on your weekday footfall.",
            "cta": "Review your weekday slots",
            "send_as": "whatsapp",
            "suppression_key": "weekday_footfall",
            "rationale": "Trigger is about weekday footfall."
        }
        """
    )

    composer = Composer(llm_client=llm)

    result = composer.compose(
        category={"slug": "gyms"},
        merchant={"name": "Test Gym"},
        trigger={"type": "footfall_drop"},
    )

    assert result["send_as"] == "whatsapp"
    assert result["body"]


def test_composer_rejects_invalid_json():
    llm = FakeLLM("not json")

    composer = Composer(llm_client=llm)

    try:
        composer.compose(
            category={"slug": "gyms"},
            merchant={"name": "Test Gym"},
            trigger={"type": "footfall_drop"},
        )
    except ValueError as exc:
        assert "invalid JSON" in str(exc)
    else:
        raise AssertionError("Expected ValueError")


def test_validator_accepts_valid_message():
    message = {
        "body": "Your weekday footfall is worth a look.",
        "cta": "Review your weekday slots",
        "send_as": "whatsapp",
        "suppression_key": "weekday_footfall",
        "rationale": "Relevant trigger.",
    }

    result = validate_composed_message(message)

    assert result == message


def test_validator_rejects_missing_field():
    message = {
        "body": "Your weekday footfall is worth a look.",
        "cta": "Review your weekday slots",
        "send_as": "whatsapp",
        "suppression_key": "weekday_footfall",
    }

    try:
        validate_composed_message(message)
    except ValidationError as exc:
        assert "rationale" in str(exc)
    else:
        raise AssertionError("Expected ValidationError")


def test_validator_rejects_invalid_channel():
    message = {
        "body": "Your weekday footfall is worth a look.",
        "cta": "Review your weekday slots",
        "send_as": "sms",
        "suppression_key": "weekday_footfall",
        "rationale": "Relevant trigger.",
    }

    try:
        validate_composed_message(message)
    except ValidationError as exc:
        assert "send_as" in str(exc)
    else:
        raise AssertionError("Expected ValidationError")