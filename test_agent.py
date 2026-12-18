import unittest
from unittest.mock import Mock, patch
from agent import run, local_chat, TOOL


def call(name="lookup_status", **args):
    return {"function": {"name": name, "arguments": args}}


class TestAgent(unittest.TestCase):
    def test_success(self):
        for lang in ["pt", "en"]:
            first = {"role": "assistant", "tool_calls": [call(reference="DEMO-02")]}
            chat = Mock(side_effect=[first, {"content": "OK"}])
            result = run("DEMO-02", lang, chat)
            self.assertEqual(result["evidence"]["attempts"], 2)
            messages, tools = chat.call_args.args
            self.assertEqual(messages[-1]["role"], "tool")
            self.assertIn("awaiting_review", messages[-1]["content"])
            self.assertEqual(tools, [])
            self.assertEqual(chat.call_count, 2)

    def test_no_free_text(self):
        chat = Mock()
        with self.assertRaises(ValueError):
            run("unknown", chat=chat)
        chat.assert_not_called()

    def test_reject_bad_calls(self):
        good = call(reference="DEMO-01")
        for calls in [[], [good, good], [call("write", reference="DEMO-01")],
                      [call(reference="DEMO-02")], [call(reference="DEMO-01", extra=1)]]:
            chat = Mock(return_value={"tool_calls": calls})
            with self.assertRaises(ValueError):
                run("DEMO-01", chat=chat)
            self.assertEqual(chat.call_count, 1)

    def test_no_loop(self):
        chat = Mock(return_value={"tool_calls": [call(reference="DEMO-01")]})
        with self.assertRaises(ValueError):
            run("DEMO-01", chat=chat)
        self.assertEqual(chat.call_count, 2)

    @patch("agent.http.client.HTTPConnection")
    def test_no_redirect(self, connection):
        client = connection.return_value
        client.getresponse.return_value.status = 302
        with self.assertRaises(RuntimeError):
            local_chat([], [TOOL])
        connection.assert_called_once_with("127.0.0.1", 11434, timeout=90)
        client.close.assert_called_once()
