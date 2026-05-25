from speech.speaker import speak

from speech.listener import listen

from speech.wakeword import (
    wait_for_wake_word
)

from core.brain import ask_ai


class Assistant:

    def start(self):

        speak(
            "System online."
        )

        while True:

            mode = (
                wait_for_wake_word()
            )

            if mode == "jarvis":

                speak(
                    "Yes?"
                )

            else:

                speak(
                    "Ready."
                )

            command = listen()

            if not command:
                continue

            if command == "exit":

                speak(
                    "Goodbye."
                )

                break

            response = ask_ai(
                command,
                mode
            )

            speak(response)