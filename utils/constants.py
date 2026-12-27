from config.settings import BASE_DIR

LOG_DIR = BASE_DIR / "logs"
DATA_DIR = BASE_DIR / "data"

EXIT_PHRASES = {
    "exit",
    "quit",
    "shutdown",
    "shut down",
    "goodbye",
    "stop listening",
}

HISTORY_LIMIT = 10
