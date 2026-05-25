from dotenv import load_dotenv
import os

load_dotenv()

AI_PROVIDER = os.getenv("AI_PROVIDER", "dummy")

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")

ASSISTANT_NAME = os.getenv("ASSISTANT_NAME", "JARVIS")
SECONDARY_ASSISTANT_NAME = os.getenv(
    "SECONDARY_ASSISTANT_NAME",
    "FRIDAY"
)

VOICE_RATE = int(os.getenv("VOICE_RATE", 180))
VOICE_VOLUME = float(os.getenv("VOICE_VOLUME", 1.0))

WAKE_WORD_1 = os.getenv(
    "WAKE_WORD_1",
    "hey jarvis"
)

WAKE_WORD_2 = os.getenv(
    "WAKE_WORD_2",
    "hey friday"
)
DEFAULT_USER_ID = os.getenv(
    "DEFAULT_USER_ID"
)