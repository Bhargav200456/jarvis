from datetime import datetime

from config.settings import (
    AI_PROVIDER
)


def dummy_response(
    message,
    mode="jarvis"
):

    message = message.lower()

    if "hello" in message:
        return "Hello."

    if "name" in message:

        if mode == "friday":
            return "FRIDAY."

        return "I am JARVIS."

    if "time" in message:

        return datetime.now().strftime(
            "Current time is %I:%M %p"
        )

    if "how are you" in message:

        if mode == "friday":
            return "All systems operational."

        return (
            "I am functioning perfectly."
        )

    return f"You said {message}"


def ask_ai(
    message,
    mode="jarvis"
):

    if AI_PROVIDER == "dummy":

        return dummy_response(
            message,
            mode
        )

    return (
        "OpenAI provider not yet implemented."
    )