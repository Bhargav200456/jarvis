from speech.listener import listen

from config.settings import (
    WAKE_WORD_1,
    WAKE_WORD_2
)


def wait_for_wake_word():

    print(
        "\nWaiting for wake word..."
    )

    while True:

        text = listen()

        if not text:
            continue

        if WAKE_WORD_1 in text:

            print(
                "\nJARVIS activated"
            )

            return "jarvis"

        if WAKE_WORD_2 in text:

            print(
                "\nFRIDAY activated"
            )

            return "friday"