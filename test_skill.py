import unittest

from flask_app import app, session_storage


class AliceSkillTests(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()
        session_storage.clear()

    def post(self, payload):
        return self.client.post("/post", json=payload)

    def test_new_session_asks_for_name(self):
        response = self.post(
            {
                "request": {"original_utterance": "", "nlu": {"entities": []}},
                "session": {"new": True, "user_id": "u1", "session_id": "s1"},
                "version": "1.0",
            }
        )
        body = response.get_json()
        self.assertEqual(response.status_code, 200)
        self.assertIn("назови", body["response"]["text"].lower())

    def test_after_name_returns_image_card(self):
        self.post(
            {
                "request": {"original_utterance": "", "nlu": {"entities": []}},
                "session": {"new": True, "user_id": "u1", "session_id": "s1"},
                "version": "1.0",
            }
        )
        response = self.post(
            {
                "request": {
                    "original_utterance": "Саша",
                    "nlu": {
                        "entities": [
                            {
                                "type": "YANDEX.FIO",
                                "value": {"first_name": "саша"},
                            }
                        ]
                    },
                },
                "session": {"new": False, "user_id": "u1", "session_id": "s1"},
                "version": "1.0",
            }
        )
        body = response.get_json()
        self.assertEqual(body["response"]["card"]["type"], "BigImage")
        self.assertIn("приятно познакомиться", body["response"]["text"].lower())

    def test_correct_guess_moves_to_continue_state(self):
        self.post(
            {
                "request": {"original_utterance": "", "nlu": {"entities": []}},
                "session": {"new": True, "user_id": "u1", "session_id": "s1"},
                "version": "1.0",
            }
        )
        self.post(
            {
                "request": {
                    "original_utterance": "Саша",
                    "nlu": {
                        "entities": [
                            {
                                "type": "YANDEX.FIO",
                                "value": {"first_name": "саша"},
                            }
                        ]
                    },
                },
                "session": {"new": False, "user_id": "u1", "session_id": "s1"},
                "version": "1.0",
            }
        )

        city = session_storage["u1"]["current_city"]
        response = self.post(
            {
                "request": {
                    "original_utterance": city,
                    "nlu": {
                        "entities": [
                            {
                                "type": "YANDEX.GEO",
                                "value": {"city": city},
                            }
                        ]
                    },
                },
                "session": {"new": False, "user_id": "u1", "session_id": "s1"},
                "version": "1.0",
            }
        )
        body = response.get_json()
        self.assertIn("верно", body["response"]["text"].lower())
        self.assertTrue(session_storage["u1"]["awaiting_continue"])


if __name__ == "__main__":
    unittest.main()
