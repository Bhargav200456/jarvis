from datetime import datetime
from pathlib import Path

from PIL import ImageGrab


def take_screenshot() -> str:
    """Capture the whole screen and save it to Pictures/JARVIS."""
    folder = Path.home() / "Pictures" / "JARVIS"
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"screenshot-{datetime.now():%Y%m%d-%H%M%S}.png"
    ImageGrab.grab(all_screens=True).save(path)
    return f"Screenshot saved as {path.name} in Pictures, JARVIS."
