import unittest
from unittest.mock import patch

from ui import worker


def drain(instance):
    events = []
    while not instance.events.empty():
        events.append(instance.events.get()[:2])
    return events


class WorkerTests(unittest.TestCase):

    def setUp(self):
        self.worker = worker.Worker()
        self.worker.voice_enabled = False

    def test_typed_command_shows_question_and_reply(self):
        with patch.object(worker, "ask_ai", return_value="Hello."):
            self.worker.submit("hello")
            self.worker.step()

        self.assertEqual(drain(self.worker), [
            ("user", "hello"),
            ("state", "thinking"),
            ("reply", "Hello."),
            ("state", "idle"),
        ])

    def test_exit_asks_window_to_close(self):
        self.worker.submit("exit")
        self.worker.step()
        self.assertIn(("quit", ""), drain(self.worker))

    def test_microphone_failure_turns_wake_word_off(self):
        self.worker.wake_enabled = True

        with patch("speech.listener.listen", side_effect=OSError("no mic")):
            self.worker.step()

        self.assertFalse(self.worker.wake_enabled)
        self.assertIn("mic_failed", [kind for kind, _ in drain(self.worker)])


if __name__ == "__main__":
    unittest.main()
