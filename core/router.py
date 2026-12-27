"""Fast keyword commands. They work offline and never reach the AI."""

import re

from commands import (
    browser,
    file_manager,
    notes,
    open_app,
    screenshot,
    system_info,
    volume,
)
from memory import memory_manager
from utils.helpers import normalize
from utils.logger import get_logger

log = get_logger("router")

FOLDER = "(desktop|documents|downloads|pictures|music|videos)"


def _remember(content):
    match = re.match(r"(?:that )?(.+?)(?: is | at |\s*=\s*)(.+)", content)

    if not match:
        return "Please say 'remember gym is 7 AM'."

    key, value = match.group(1).strip(), match.group(2).strip()

    try:
        memory_manager.remember(key, value)
    except Exception:
        log.exception("Could not save memory")
        return "Failed to save memory."

    return f"I have remembered {key}."


def _forget(key):
    try:
        if memory_manager.recall(key) is None:
            return f"I have nothing saved for {key}."
        memory_manager.forget(key)
    except Exception:
        log.exception("Could not delete memory")
        return "I could not reach my memory."

    return f"I have forgotten {key}."


def _recall(key):
    try:
        value = memory_manager.recall(key)
    except Exception:
        log.exception("Could not read memory")
        return None

    return f"{key} is {value}" if value else None


# (pattern, handler). Patterns must match the whole sentence.
ROUTES = [
    (r"remember (.+)", _remember),
    (r"forget (?:about )?(.+)", _forget),
    (r"(?:hello|hi|hey)", lambda: "Hello."),
    (r"(?:what(?:'s| is) the time|what time is it|time)", system_info.get_time),
    (r"(?:what(?:'s| is) (?:the|today's) date|date)", system_info.get_date),
    (r"(?:system status|system info|battery status)", system_info.system_status),
    (r"(?:take a )?screenshot", screenshot.take_screenshot),
    (r"(?:take a note|make a note|note)(?: that)? (.+)", notes.add_note),
    (r"(?:read|show)(?: me)?(?: my)? notes", notes.read_notes),
    (r"(?:what(?:'s| is) the )?volume", volume.get_volume),
    (r"(?:set )?(?:the )?volume (?:to )?(\d+)(?: ?percent| ?%)?",
     lambda level: volume.set_volume(int(level))),
    (r"(?:volume up|increase(?: the)? volume)", lambda: volume.change_volume(10)),
    (r"(?:volume down|decrease(?: the)? volume|lower(?: the)? volume)",
     lambda: volume.change_volume(-10)),
    (r"mute", lambda: volume.set_mute(True)),
    (r"unmute", lambda: volume.set_mute(False)),
    (rf"open (?:my )?{FOLDER}(?: folder)?", file_manager.open_folder),
    (rf"list (?:my )?(?:files in )?(?:my )?{FOLDER}(?: files)?",
     file_manager.list_files),
    (r"open (youtube|google|gmail|github|whatsapp|\S+\.(?:com|org|net|in|io))",
     browser.open_website),
    (r"(?:search(?: for| google for)?|google) (.+)", browser.web_search),
    (r"play (.+?)(?: on youtube)?", browser.play_on_youtube),
    (r"(?:open|launch|start) (.+)", open_app.open_app),
]


def route(message):
    """Return a reply, or None if this is not a built-in command."""
    text = normalize(message)

    for pattern, handler in ROUTES:
        match = re.fullmatch(pattern, text)
        if not match:
            continue

        try:
            return handler(*match.groups())
        except Exception:
            log.exception("Command failed: %s", text)
            return "Sorry, that command failed."

    # "what is X" is answered from memory only when something was saved.
    match = re.fullmatch(r"(?:what|when|where)(?: is|'s) (?:my )?(.+)", text)

    if match:
        return _recall(match.group(1))

    return None
