from speech.speaker import speak
from speech.listener import listen
from speech.wakeword import wait_for_wake_word

from core.brain import ask_ai


class Assistant:

    def start(self):

        speak("System online.")

        while True:

            # Wait for wake word
            mode = wait_for_wake_word()

            if mode == "jarvis":
                speak("Yes?")
            else:
                speak("Ready.")

            # Listen for command
            command = listen()

            if not command:
                speak(
                    "I did not hear anything."
                )
                continue

            print(
                f"\nCOMMAND RECEIVED: {command}"
            )

            # Exit command
            if (
                command.lower() == "exit"
                or command.lower() == "shutdown"
            ):
                speak("Goodbye.")
                break

            # Send to AI brain
            response = ask_ai(
                command,
                mode
            )

            print(
                f"\nRESPONSE: {response}"
            )

            # Speak response
            speak(response)