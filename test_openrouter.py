
from app.openrouter_client import OpenRouterClient


def main():
    try:
        router = OpenRouterClient()

        response = router.generate_response(
            "Reply with exactly: AnalystDesk connection successful."
        )

        print("OpenRouter API response:")
        print(response)

    except Exception as error:
        print(f"API request failed: {error}")


if __name__ == "__main__":
    main()
