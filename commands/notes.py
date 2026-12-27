from datetime import datetime

from utils.constants import DATA_DIR

NOTES_FILE = DATA_DIR / "notes.txt"


def add_note(text: str) -> str:
    """Save a short note for the user."""
    text = " ".join(text.split())

    if not text:
        return "What should the note say?"

    NOTES_FILE.parent.mkdir(exist_ok=True)

    with NOTES_FILE.open("a", encoding="utf-8") as file:
        file.write(f"{datetime.now():%Y-%m-%d %H:%M}\t{text}\n")

    return "Note saved."


def read_notes() -> str:
    """Read the user's five most recent notes."""
    if not NOTES_FILE.exists():
        return "You have no notes."

    lines = NOTES_FILE.read_text(encoding="utf-8").splitlines()[-5:]
    notes = [line.split("\t", 1)[-1] for line in lines]

    if not notes:
        return "You have no notes."

    return "Your latest notes: " + "; ".join(notes)
