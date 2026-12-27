from dotenv import load_dotenv
from pathlib import Path
import os

BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")

AI_PROVIDER = os.getenv("AI_PROVIDER", "dummy").strip().lower()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.1-flash-lite").strip()

ASSISTANT_NAME = os.getenv("ASSISTANT_NAME", "JARVIS")
SECONDARY_ASSISTANT_NAME = os.getenv(
    "SECONDARY_ASSISTANT_NAME",
    "FRIDAY"
)

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://127.0.0.1:11434").rstrip("/")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.2:3b").strip()

VOICE_RATE = int(os.getenv("VOICE_RATE", 180))
VOICE_VOLUME = float(os.getenv("VOICE_VOLUME", 1.0))

WAKE_WORD_1 = os.getenv("WAKE_WORD_1", "hey jarvis").lower()
WAKE_WORD_2 = os.getenv("WAKE_WORD_2", "hey friday").lower()

DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "5432")
DB_NAME = os.getenv("DB_NAME", "jarvis")
DB_USER = os.getenv("DB_USER", "postgres")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")

DEFAULT_USER_ID = os.getenv("DEFAULT_USER_ID") or "default"
