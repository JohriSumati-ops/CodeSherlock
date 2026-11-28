import os
from pathlib import Path

from dotenv import load_dotenv
from groq import Groq


# Load backend/.env regardless of the directory from which
# the application is started.
BACKEND_DIR = Path(__file__).resolve().parent.parent
ENV_PATH = BACKEND_DIR / ".env"

load_dotenv(dotenv_path=ENV_PATH)

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_MODEL = os.getenv(
    "GROQ_MODEL",
    "llama-3.3-70b-versatile"
)


def get_groq_client():
    """Create and return an authenticated Groq client."""

    if not GROQ_API_KEY:
        raise RuntimeError(
            "GROQ_API_KEY is missing. Check backend/.env."
        )

    return Groq(api_key=GROQ_API_KEY)


def generate_completion(
    messages: list,
    temperature: float = 0.2,
    max_tokens: int = 4096
):
    """Send a chat-completion request to Groq."""

    client = get_groq_client()

    response = client.chat.completions.create(
        model=GROQ_MODEL,
        messages=messages,
        temperature=temperature,
        max_tokens=max_tokens
    )

    return response.choices[0].message.content


def test_groq_connection():
    """Verify that the configured Groq API is reachable."""

    response = generate_completion(
        messages=[
            {
                "role": "user",
                "content": (
                    "Reply with exactly: "
                    "CodeSherlock Groq connection successful."
                )
            }
        ],
        temperature=0,
        max_tokens=50
    )

    return response