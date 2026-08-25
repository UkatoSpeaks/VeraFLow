from app.llm.client import MistralClient


def test_mistral_connection():
    client = MistralClient()

    response = client.generate(
        system_prompt="You are a concise assistant.",
        user_prompt="Reply with exactly: VeraFlow works.",
    )

    assert response
    print(response)