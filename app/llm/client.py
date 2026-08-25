import os

from dotenv import load_dotenv
from mistralai.client import Mistral


load_dotenv()


class MistralClient:
    def __init__(self) -> None:
        api_key = os.getenv("MISTRAL_API_KEY")

        if not api_key:
            raise RuntimeError(
                "MISTRAL_API_KEY is not set. "
                "Make sure it exists in your .env file."
            )

        self.model = os.getenv(
            "MISTRAL_MODEL",
            "mistral-small-latest",
        )

        self.client = Mistral(api_key=api_key)

    def generate(
        self,
        system_prompt: str,
        user_prompt: str,
    ) -> str:
        response = self.client.chat.complete(
            model=self.model,
            messages=[
                {
                    "role": "system",
                    "content": system_prompt,
                },
                {
                    "role": "user",
                    "content": user_prompt,
                },
            ],
            temperature=0,
        )

        return response.choices[0].message.content or ""