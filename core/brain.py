import re
from functools import wraps

from commands import (
    browser,
    file_manager,
    notes,
    open_app,
    screenshot,
    system_info,
    volume,
)
from config import settings
from core import context_manager, ollama_client
from core.router import route
from memory import memory_manager
from utils.helpers import speakable
from utils.logger import get_logger

log = get_logger("brain")

_client = None


def save_memory(key: str, value: str) -> str:
    """Remember a fact about the user, e.g. key 'gym', value '7 AM'."""
    memory_manager.remember(key, value)
    return f"Remembered {key}."


TOOLS = [
    save_memory,
    open_app.open_app,
    browser.open_website,
    browser.web_search,
    browser.play_on_youtube,
    file_manager.open_folder,
    file_manager.list_files,
    file_manager.open_file,
    notes.add_note,
    notes.read_notes,
    screenshot.take_screenshot,
    system_info.get_time,
    system_info.get_date,
    system_info.system_status,
    volume.get_volume,
    volume.set_volume,
    volume.change_volume,
    volume.set_mute,
]


# Tried when the configured model is overloaded or too slow.
FALLBACK_MODEL = "gemini-3.5-flash-lite"


def _is_busy(error):
    return (
        getattr(error, "code", None) in (503, 504)
        or "Timeout" in type(error).__name__
    )


def _tracked(tool, used):
    @wraps(tool)
    def run(*args, **kwargs):
        used.append(tool.__name__)
        return tool(*args, **kwargs)

    return run


def gemini_response(message, mode="jarvis"):
    global _client

    from google import genai
    from google.genai import types

    if _client is None:
        _client = genai.Client(
            api_key=settings.GEMINI_API_KEY,
            http_options=types.HttpOptions(timeout=15_000),
        )

    history = context_manager.history()
    prompt = context_manager.system_prompt(mode)
    models = list(dict.fromkeys([settings.GEMINI_MODEL, FALLBACK_MODEL]))
    used = []

    for model in models:
        chat = _client.chats.create(
            model=model,
            history=history,
            config=types.GenerateContentConfig(
                system_instruction=prompt,
                tools=[_tracked(tool, used) for tool in TOOLS],
                automatic_function_calling=types.AutomaticFunctionCallingConfig(
                    maximum_remote_calls=5
                ),
            ),
        )

        try:
            reply = chat.send_message(message).text
        except Exception as error:
            # Retrying after a command ran could run it a second time.
            if model == models[-1] or used or not _is_busy(error):
                raise
            log.warning("%s is busy, trying %s", model, models[models.index(model) + 1])
            continue

        return speakable(reply or "Done.")


# Small local models call tools even for chit-chat, so they are only offered
# the commands whose words appear in the request.
TOOL_HINTS = {
    r"remember|don't forget": ["save_memory"],
    r"open|launch|start|run|need|bring up": [
        "open_app", "open_website", "open_folder", "open_file"
    ],
    r"website|browser": ["open_website"],
    r"search|google|look up": ["web_search"],
    r"play|youtube|song|music|video": ["play_on_youtube"],
    r"files?|folder|downloads|documents|desktop|pictures": [
        "list_files", "open_folder", "open_file"
    ],
    r"note|notes|jot": ["add_note", "read_notes"],
    r"screenshot|capture": ["take_screenshot"],
    r"time|clock": ["get_time"],
    r"date|day is it|today's day": ["get_date"],
    r"cpu|ram|memory usage|battery|disk|computer|system|laptop": [
        "system_status"
    ],
    r"volume|sound|loud|louder|quiet|quieter|mute|unmute": [
        "get_volume", "set_volume", "change_volume", "set_mute"
    ],
}


def relevant_tools(message):
    text = message.lower()
    wanted = {
        name
        for pattern, names in TOOL_HINTS.items()
        if re.search(rf"\b(?:{pattern})\b", text)
        for name in names
    }
    return [tool for tool in TOOLS if tool.__name__ in wanted]


def ollama_response(message, mode="jarvis"):
    reply = ollama_client.chat(
        message,
        context_manager.system_prompt(mode),
        context_manager.history(),
        relevant_tools(message),
    )
    return speakable(reply or "Done.")


def _ai_error(error):
    code = getattr(error, "code", None)

    if code == 429:
        return "The free Gemini limit is used up for now. Try again later."
    if code in (400, 401, 403):
        return "Gemini rejected the request. Check the API key in the env file."
    if _is_busy(error):
        return "Gemini is busy right now. Please try again."
    if code == 404:
        return "That Gemini model is not available. Check GEMINI_MODEL."

    return "I could not reach Gemini."


def ask_ai(message, mode="jarvis"):
    reply = route(message)

    if reply is not None:
        return reply

    try:
        if settings.AI_PROVIDER == "ollama":
            reply = ollama_response(message, mode)
        elif settings.AI_PROVIDER == "gemini" and settings.GEMINI_API_KEY:
            reply = gemini_response(message, mode)
        else:
            return (
                "I can only run built-in commands until an AI is set up."
            )
    except Exception as error:
        log.exception("AI request failed")
        if settings.AI_PROVIDER == "ollama":
            return "I could not reach Llama. Check that Ollama is running."
        return _ai_error(error)

    context_manager.record(message, reply)
    return reply
