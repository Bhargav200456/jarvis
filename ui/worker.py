"""Background thread for speech, AI and database work, so the window stays live."""

import queue
import threading

from core.brain import ask_ai
from memory.db import init_db
from utils.constants import EXIT_PHRASES
from utils.helpers import normalize
from utils.logger import get_logger

log = get_logger("worker")


class Worker(threading.Thread):
    """Reports to the window through `events` as (kind, value, persona)."""

    def __init__(self):
        super().__init__(daemon=True)
        self.jobs = queue.Queue()
        self.events = queue.Queue()
        self.wake_enabled = False
        self.voice_enabled = True
        self.mode = "jarvis"

    def emit(self, kind, value=""):
        self.events.put((kind, value, self.mode))

    def submit(self, text):
        self.jobs.put(("command", text))

    def push_to_talk(self):
        self.jobs.put(("listen", None))

    def run(self):
        try:
            # Windows speech and volume control need COM set up per thread.
            import comtypes

            comtypes.CoInitialize()
        except (ImportError, OSError):
            log.exception("COM unavailable")

        try:
            init_db()
        except Exception as error:
            log.exception("Database unavailable")
            self.emit("notice", f"Memory is off (database error: {error})")

        self.emit("state", "idle")

        while True:
            self.step()

    def step(self):
        try:
            # Don't block while the wake word needs the microphone.
            kind, value = self.jobs.get(timeout=0.05 if self.wake_enabled else 0.5)
        except queue.Empty:
            if self.wake_enabled:
                self.wait_for_wake_word()
            return

        try:
            if kind == "command":
                self.handle(value)
            else:
                self.hear_command()
        except Exception as error:
            log.exception("Worker job failed")
            self.emit("notice", f"Something went wrong: {error}")

        self.emit("state", "idle")

    def _listen(self, timeout):
        """Return the words heard, or None if the microphone failed."""
        try:
            from speech.listener import listen

            return listen(timeout=timeout)
        except Exception as error:
            log.exception("Listening failed")
            self.wake_enabled = False
            self.emit("mic_failed", f"Microphone unavailable: {error}")
            return None

    def wait_for_wake_word(self):
        from speech.wakeword import match_wake_word

        self.emit("state", "waiting")
        heard = self._listen(timeout=2)
        found = match_wake_word(heard) if heard else None

        # The user may have switched the wake word off while we listened.
        if not found or not self.wake_enabled:
            if not self.wake_enabled:
                self.emit("state", "idle")
            return

        self.mode, command = found

        if command:
            self.handle(command)
        else:
            self.reply("Yes?" if self.mode == "jarvis" else "Ready.")
            self.hear_command()

        self.emit("state", "idle")

    def hear_command(self):
        self.emit("state", "listening")
        command = self._listen(timeout=5)

        if command:
            self.handle(command)
        elif command == "":
            self.emit("notice", "I did not hear anything.")

    def handle(self, command):
        self.emit("user", command)

        if normalize(command) in EXIT_PHRASES:
            self.reply("Goodbye.")
            self.emit("quit")
            return

        self.emit("state", "thinking")
        self.reply(ask_ai(command, self.mode))

    def reply(self, text):
        self.emit("reply", text)

        if not self.voice_enabled:
            return

        self.emit("state", "speaking")

        from speech.speaker import speak

        speak(text, self.mode)
