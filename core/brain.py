from datetime import datetime

from config.settings import AI_PROVIDER

from memory.memory_manager import (
    remember,
    recall
)


def dummy_response(
    message,
    mode="jarvis"
):

    print(f"\nDEBUG: {message}")

    text = message.lower().strip()

    # ==================================
    # MEMORY SAVE
    # ==================================

    if text.startswith("remember"):

        content = text.replace(
            "remember",
            "",
            1
        ).strip()

        key = None
        value = None

        if " is " in content:

            key, value = content.split(
                " is ",
                1
            )

        elif " at " in content:

            key, value = content.split(
                " at ",
                1
            )

        elif "=" in content:

            key, value = content.split(
                "=",
                1
            )

        if key and value:

            try:

                print(
                    f"\nSaving memory: "
                    f"{key.strip()} = "
                    f"{value.strip()}"
                )

                remember(
                    key.strip(),
                    value.strip()
                )

                return (
                    f"I have remembered "
                    f"{key.strip()}."
                )

            except Exception as e:

                print(
                    f"\nDatabase Error: {e}"
                )

                return (
                    "Failed to save memory."
                )

        return (
            "Please say "
            "'remember gym is 7 AM'"
        )

    # ==================================
    # MEMORY RECALL
    # ==================================

    if (
        text.startswith("what is")
        or text.startswith("when is")
    ):

        key = text

        key = key.replace(
            "what is",
            ""
        )

        key = key.replace(
            "when is",
            ""
        )

        key = key.replace(
            "?",
            ""
        ).strip()

        value = recall(key)

        if value:

            return (
                f"{key} is {value}"
            )

        return (
            "I do not know that yet."
        )

    # ==================================
    # BUILT-IN COMMANDS
    # ==================================

    if "hello" in text:

        return "Hello."

    if "hi" == text:

        return "Hello."

    if "how are you" in text:

        if mode == "friday":

            return (
                "All systems operational."
            )

        return (
            "I am functioning normally."
        )

    if "name" in text:

        if mode == "friday":

            return "FRIDAY."

        return "I am JARVIS."

    if "time" in text:

        return datetime.now().strftime(
            "Current time is %I:%M %p"
        )

    if "date" in text:

        return datetime.now().strftime(
            "Today is %d %B %Y"
        )

    # ==================================
    # DEFAULT
    # ==================================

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
        "OpenAI provider "
        "not implemented yet."
    )