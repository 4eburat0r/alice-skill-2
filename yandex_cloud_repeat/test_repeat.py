import unittest

from main import handler


class RepeatFunctionTests(unittest.TestCase):
    def test_repeats_utterance(self):
        payload = {
            "request": {"original_utterance": "Привет"},
            "session": {"user_id": "u1"},
            "version": "1.0",
        }
        response = handler(payload, {})
        self.assertEqual(response["response"]["text"], "Привет")
        self.assertFalse(response["response"]["end_session"])

    def test_greets_on_empty_utterance(self):
        payload = {
            "request": {"original_utterance": ""},
            "session": {"user_id": "u1"},
            "version": "1.0",
        }
        response = handler(payload, {})
        self.assertIn("Повторюн", response["response"]["text"])


if __name__ == "__main__":
    unittest.main()
