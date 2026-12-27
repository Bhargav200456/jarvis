import unittest
from unittest.mock import MagicMock, patch

from core import brain


class Busy(Exception):
    code = 503


class FallbackTests(unittest.TestCase):

    def run_with(self, send):
        client = MagicMock()
        client.chats.create.side_effect = send

        with patch.object(brain, "_client", client), \
                patch.object(brain.context_manager, "history", return_value=[]), \
                patch.object(brain.context_manager, "system_prompt",
                             return_value=""):
            return client, brain.gemini_response("hi")

    def test_busy_model_falls_back(self):
        busy, fine = MagicMock(), MagicMock()
        busy.send_message.side_effect = Busy
        fine.send_message.return_value.text = "Hello."
        client, reply = self.run_with([busy, fine])
        self.assertEqual(reply, "Hello.")
        self.assertEqual(client.chats.create.call_count, 2)

    def test_no_retry_after_a_command_ran(self):
        def create(**kwargs):
            def send(message):
                tools = {t.__name__: t for t in kwargs["config"].tools}
                tools["get_time"]()
                raise Busy

            chat = MagicMock()
            chat.send_message.side_effect = send
            return chat

        with self.assertRaises(Busy):
            self.run_with(create)


class ToolChoiceTests(unittest.TestCase):

    def names(self, message):
        return [tool.__name__ for tool in brain.relevant_tools(message)]

    def test_chat_gets_no_tools(self):
        self.assertEqual(self.names("tell me a joke"), [])
        self.assertEqual(self.names("what is the capital of Japan"), [])

    def test_volume_request_gets_volume_tools(self):
        self.assertIn("set_volume", self.names("make it quieter"))


if __name__ == "__main__":
    unittest.main()
