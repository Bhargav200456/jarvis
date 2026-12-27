import unittest
from unittest.mock import patch

from core import ollama_client


def set_volume(percent: int) -> str:
    """Set the volume."""
    return f"Volume set to {percent}."


class OllamaTests(unittest.TestCase):

    def test_tool_call_is_run_and_answered(self):
        call = {"function": {"name": "set_volume",
                             "arguments": {"percent": "40"}}}
        answers = [{"role": "assistant", "tool_calls": [call]},
                   {"role": "assistant", "content": "Done, 40 percent."}]

        with patch.object(ollama_client, "_post", side_effect=answers) as post:
            reply = ollama_client.chat("quieter", "", [], [set_volume])

        self.assertEqual(reply, "Done, 40 percent.")
        sent = post.call_args.args[0]["messages"]
        self.assertEqual(sent[-1]["content"], "Volume set to 40.")


if __name__ == "__main__":
    unittest.main()
