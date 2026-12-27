import re

from config.settings import WAKE_WORD_1, WAKE_WORD_2
from speech.listener import listen

PATTERNS = (
    ("jarvis", rf"\b(?:{re.escape(WAKE_WORD_1)}|jarvis|jarv)\b"),
    ("friday", rf"\b(?:{re.escape(WAKE_WORD_2)}|hey fri day|friday)\b"),
)


def match_wake_word(text):
    """Return (mode, command said after the wake word), or None."""
    for mode, pattern in PATTERNS:
        match = re.search(pattern, text.lower())
        if match:
            return mode, text[match.end():].strip(" ,.!?")

    return None


def wait_for_wake_word():
    print("\nWaiting for wake word...")

    while True:
        found = match_wake_word(listen())

        if found:
            return found
