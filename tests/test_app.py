import unittest

from app import app


class AppTests(unittest.TestCase):
    def test_local_chat_endpoint_answers_without_whatsapp(self):
        client = app.test_client()

        response = client.post("/chat/test", json={"message": "Tem creatina?"})

        self.assertEqual(response.status_code, 200)
        payload = response.get_json()
        self.assertIn("reply", payload)
        self.assertIn("Creatina", payload["reply"])
        self.assertFalse(payload["persisted"])

    def test_stats_endpoint_returns_counts(self):
        client = app.test_client()

        response = client.get("/stats")

        self.assertEqual(response.status_code, 200)
        payload = response.get_json()
        self.assertIn("total_messages", payload)
        self.assertIn("total_contacts", payload)


if __name__ == "__main__":
    unittest.main()
