import unittest
from unittest.mock import patch

from commands import file_manager
from core import brain, router
from speech.wakeword import match_wake_word


class RouterTests(unittest.TestCase):

    def test_remember_keeps_key_and_value(self):
        with patch.object(router.memory_manager, "remember") as save:
            router.route("Remember gym is 7 AM.")
        save.assert_called_once_with("gym", "7 am")

    def test_unknown_question_goes_to_ai(self):
        with patch.object(router.memory_manager, "recall", return_value=None):
            self.assertIsNone(router.route("what is a black hole"))

    def test_words_inside_a_sentence_do_not_trigger_commands(self):
        with patch.object(router.memory_manager, "recall", return_value=None):
            self.assertIsNone(router.route("explain time complexity"))
            self.assertIsNone(router.route("tell me about this update"))

    def test_volume_level(self):
        with patch.object(router.volume, "set_volume", return_value="ok") as f:
            self.assertEqual(router.route("set volume to 40 percent"), "ok")
        f.assert_called_once_with(40)

    def test_no_key_gives_clear_message(self):
        with patch.object(brain.settings, "GEMINI_API_KEY", ""), \
                patch.object(brain.settings, "AI_PROVIDER", "gemini"), \
                patch.object(brain, "route", return_value=None):
            self.assertIn("AI is set up", brain.ask_ai("tell me a joke"))

    def test_programs_are_not_opened_as_files(self):
        import tempfile
        from pathlib import Path

        with tempfile.TemporaryDirectory() as folder:
            Path(folder, "setup.exe").touch()
            with patch.object(file_manager, "_folder", return_value=Path(folder)), \
                    patch.object(file_manager.os, "startfile") as start:
                file_manager.open_file("setup", "downloads")
            start.assert_not_called()


class WakeWordTests(unittest.TestCase):

    def test_command_in_same_breath(self):
        self.assertEqual(
            match_wake_word("hey jarvis open notepad"),
            ("jarvis", "open notepad"),
        )

    def test_no_wake_word(self):
        self.assertIsNone(match_wake_word("open notepad"))


if __name__ == "__main__":
    unittest.main()
