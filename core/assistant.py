from config import settings
from core.brain import ask_ai
from memory.db import init_db
from utils.constants import EXIT_PHRASES
from utils.helpers import normalize
from utils.logger import get_logger

log = get_logger("assistant")


class Assistant:

    def __init__(self, text_mode=False):
        self.text_mode = text_mode

    def say(self, text, mode="jarvis"):
        if self.text_mode:
            print(f"{mode.upper()}: {text}")
            return

        from speech.speaker import speak

        speak(text, mode)

    def handle(self, command, mode="jarvis"):
        """Answer one command. Returns False when the user wants to quit."""
        log.info("Command: %s", command)

        if normalize(command) in EXIT_PHRASES:
            self.say("Goodbye.", mode)
            return False

        self.say(ask_ai(command, mode), mode)
        return True

    def start(self):
        try:
            init_db()
        except Exception as error:
            log.exception("Database unavailable")
            print(f"Memory is off (database error: {error})")

        if settings.AI_PROVIDER == "gemini" and not settings.GEMINI_API_KEY:
            print("GEMINI_API_KEY is empty in .env: built-in commands only.")

        self.say("System online.")

        try:
            if self.text_mode:
                self._run_text()
            else:
                self._run_voice()
        except (KeyboardInterrupt, EOFError):
            print()

    def _run_text(self):
        while True:
            command = input("\nYou: ").strip()

            if command and not self.handle(command):
                return

    def _run_voice(self):
        from speech.listener import MicrophoneError, listen
        from speech.wakeword import wait_for_wake_word

        try:
            while True:
                mode, command = wait_for_wake_word()

                if not command:
                    self.say("Yes?" if mode == "jarvis" else "Ready.", mode)
                    command = listen()

                if not command:
                    self.say("I did not hear anything.", mode)
                    continue

                print(f"\nCOMMAND RECEIVED: {command}")

                if not self.handle(command, mode):
                    return
        except MicrophoneError as error:
            print(f"Microphone unavailable ({error}). Switching to typing.")
            self.text_mode = True
            self._run_text()
