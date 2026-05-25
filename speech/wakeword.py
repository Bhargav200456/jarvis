from speech.listener import listen


def wait_for_wake_word():

    print(
        "\nWaiting for wake word..."
    )

    while True:

        text = listen()

        if not text:
            continue

        text = text.lower()

        print(
            f"\nWake Word Check: {text}"
        )

        # JARVIS

        if (
            "jarvis" in text
            or "jarv" in text
            or "hey jarvis" in text
        ):

            print(
                "\nJARVIS activated"
            )

            return "jarvis"

        # FRIDAY

        if (
            "friday" in text
            or "fri day" in text
            or "hey friday" in text
        ):

            print(
                "\nFRIDAY activated"
            )

            return "friday"