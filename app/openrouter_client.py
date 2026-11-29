
import os

from dotenv import load_dotenv
from openai import OpenAI


class OpenRouterClient:
    """Manages the connection to the OpenRouter API."""

    def __init__(self):
        load_dotenv()

        api_key = os.getenv("OPENROUTER_API_KEY")

        if not api_key:
            raise ValueError("OPENROUTER_API_KEY is missing.")

        self.client = OpenAI(
            api_key=api_key,
            base_url="https://openrouter.ai/api/v1",
        )

    def generate_response(self, prompt: str) -> str:
        """Send a prompt to the configured language model."""

        response = self.client.chat.completions.create(
            model="openai/gpt-4o-mini",
            messages=[
                {"role": "user", "content": prompt}
            ],
            temperature=0.2,
        )

        return response.choices[0].message.content or ""
    
    def generate_json_response(self, prompt: str) -> str:
        """Request a structured JSON response from the language model."""

        response = self.client.chat.completions.create(
            model="openai/gpt-4o-mini",
            messages=[
                {
                    "role": "system",
                    "content": (
                        "Return only a valid JSON object. "
                        "Do not include Markdown or explanations outside JSON."
                    ),
                },
                {"role": "user", "content": prompt},
            ],
            response_format={"type": "json_object"},
            temperature=0,
        )

        return response.choices[0].message.content or "{}"

