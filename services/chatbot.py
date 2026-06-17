from typing import Any

from services.ai import AIResponder
from services.memory import ChatMemory
from services.static_router import find_static_reply


class ChatbotEngine:
    def __init__(
        self,
        memory: ChatMemory,
        ai: AIResponder,
        business_profile: dict[str, Any],
        ai_enabled: bool,
        static_router_enabled: bool,
        max_history_messages: int,
    ) -> None:
        self.memory = memory
        self.ai = ai
        self.business_profile = business_profile
        self.ai_enabled = ai_enabled
        self.static_router_enabled = static_router_enabled
        self.max_history_messages = max_history_messages

    def reply_to_text(
        self,
        contact: str,
        text: str,
        customer_name: str = "",
        save: bool = True,
    ) -> str:
        history = self.memory.get_history(contact, self.max_history_messages)

        if save:
            self.memory.add_message(contact, "user", text)

        reply = None
        if self.static_router_enabled:
            reply = find_static_reply(text, self.business_profile)

        if reply is None:
            reply = self._ai_or_handoff(text, history, customer_name)

        if save:
            self.memory.add_message(contact, "assistant", reply)

        return reply

    def _ai_or_handoff(
        self,
        text: str,
        history: list[dict[str, str]],
        customer_name: str,
    ) -> str:
        if not self.ai_enabled:
            return self.business_profile.get(
                "human_handoff",
                "Vou chamar um atendente para continuar com voce.",
            )

        try:
            return self.ai.reply(text, history, customer_name)
        except Exception:
            return (
                "Tive um problema para responder automaticamente agora. "
                "Vou chamar um atendente para continuar com voce."
            )
