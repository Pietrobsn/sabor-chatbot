from typing import Any

from services.business import build_developer_prompt


class AIResponder:
    def __init__(
        self,
        api_key: str,
        model: str,
        business_profile: dict[str, Any],
        max_output_tokens: int,
    ) -> None:
        self.model = model
        self.business_profile = business_profile
        self.max_output_tokens = max_output_tokens
        self.client = None

        if api_key:
            from openai import OpenAI

            self.client = OpenAI(api_key=api_key)

    @property
    def is_configured(self) -> bool:
        return self.client is not None

    def reply(
        self,
        user_message: str,
        history: list[dict[str, str]],
        customer_name: str = "",
    ) -> str:
        if not self.client:
            return (
                "Oi! O atendimento inteligente ainda nao foi configurado. "
                "Vou chamar um atendente para continuar com voce."
            )

        customer_context = ""
        if customer_name:
            customer_context = f"Nome do cliente no WhatsApp: {customer_name}\n"

        response = self.client.responses.create(
            model=self.model,
            input=[
                {
                    "role": "developer",
                    "content": build_developer_prompt(self.business_profile),
                },
                *history,
                {"role": "user", "content": f"{customer_context}Mensagem: {user_message}"},
            ],
            max_output_tokens=self.max_output_tokens,
            prompt_cache_key=f"business:{self.business_profile.get('business_name', 'default')}",
        )

        output = response.output_text.strip()
        if not output:
            return "Nao consegui montar uma resposta agora. Posso chamar um atendente?"

        return output[:3500]
