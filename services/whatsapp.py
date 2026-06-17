from dataclasses import dataclass
from typing import Any

import requests


@dataclass
class IncomingMessage:
    message_id: str
    contact: str
    contact_name: str
    message_type: str
    text: str
    timestamp: str


def extract_incoming_messages(payload: dict[str, Any]) -> list[IncomingMessage]:
    messages: list[IncomingMessage] = []

    for entry in payload.get("entry", []):
        for change in entry.get("changes", []):
            value = change.get("value", {})
            contact_names = {
                contact.get("wa_id"): contact.get("profile", {}).get("name", "")
                for contact in value.get("contacts", [])
            }

            for item in value.get("messages", []):
                contact = item.get("from", "")
                message_type = item.get("type", "")
                text = ""

                if message_type == "text":
                    text = item.get("text", {}).get("body", "")

                messages.append(
                    IncomingMessage(
                        message_id=item.get("id", ""),
                        contact=contact,
                        contact_name=contact_names.get(contact, ""),
                        message_type=message_type,
                        text=text.strip(),
                        timestamp=item.get("timestamp", ""),
                    )
                )

    return [message for message in messages if message.message_id and message.contact]


class WhatsAppClient:
    def __init__(
        self,
        token: str,
        phone_number_id: str,
        api_version: str,
        timeout_seconds: int = 20,
    ) -> None:
        self.token = token
        self.phone_number_id = phone_number_id
        self.api_version = api_version
        self.timeout_seconds = timeout_seconds

    @property
    def is_configured(self) -> bool:
        return bool(self.token and self.phone_number_id)

    @property
    def messages_url(self) -> str:
        return (
            f"https://graph.facebook.com/{self.api_version}/"
            f"{self.phone_number_id}/messages"
        )

    def _headers(self) -> dict[str, str]:
        return {
            "Authorization": f"Bearer {self.token}",
            "Content-Type": "application/json",
        }

    def send_text(self, to: str, body: str) -> None:
        if not self.is_configured:
            raise RuntimeError("WhatsApp nao configurado: preencha token e phone number id.")

        response = requests.post(
            self.messages_url,
            headers=self._headers(),
            json={
                "messaging_product": "whatsapp",
                "recipient_type": "individual",
                "to": to,
                "type": "text",
                "text": {"preview_url": False, "body": body},
            },
            timeout=self.timeout_seconds,
        )
        response.raise_for_status()

    def mark_as_read(self, message_id: str) -> None:
        if not self.is_configured:
            return

        response = requests.post(
            self.messages_url,
            headers=self._headers(),
            json={
                "messaging_product": "whatsapp",
                "status": "read",
                "message_id": message_id,
            },
            timeout=self.timeout_seconds,
        )
        response.raise_for_status()
