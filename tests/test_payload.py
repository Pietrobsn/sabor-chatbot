import hashlib
import hmac
import unittest

from services.security import is_valid_meta_signature
from services.whatsapp import extract_incoming_messages


class WebhookPayloadTests(unittest.TestCase):
    def test_extracts_text_message(self):
        payload = {
            "entry": [
                {
                    "changes": [
                        {
                            "value": {
                                "contacts": [
                                    {
                                        "wa_id": "5511999999999",
                                        "profile": {"name": "Pietro"},
                                    }
                                ],
                                "messages": [
                                    {
                                        "from": "5511999999999",
                                        "id": "wamid.123",
                                        "timestamp": "1234567890",
                                        "type": "text",
                                        "text": {"body": "Oi, qual o cardapio?"},
                                    }
                                ],
                            }
                        }
                    ]
                }
            ]
        }

        messages = extract_incoming_messages(payload)

        self.assertEqual(len(messages), 1)
        self.assertEqual(messages[0].contact, "5511999999999")
        self.assertEqual(messages[0].contact_name, "Pietro")
        self.assertEqual(messages[0].text, "Oi, qual o cardapio?")

    def test_validates_meta_signature(self):
        secret = "abc123"
        body = b'{"ok":true}'
        signature = "sha256=" + hmac.new(secret.encode(), body, hashlib.sha256).hexdigest()

        self.assertTrue(is_valid_meta_signature(body, signature, secret))
        self.assertFalse(is_valid_meta_signature(body, "sha256=errada", secret))


if __name__ == "__main__":
    unittest.main()
