import json
from pathlib import Path
from typing import Any


DEFAULT_PROFILE: dict[str, Any] = {
    "business_name": "Sabor",
    "description": "Atendimento via WhatsApp para clientes.",
    "tone": "amigavel, claro e objetivo",
    "address": "",
    "opening_hours": "",
    "delivery_areas": [],
    "payment_methods": [],
    "catalog": [],
    "menu": [],
    "services": [],
    "human_handoff": "Posso chamar um atendente para continuar com voce.",
    "quick_replies": [],
    "faqs": [],
    "categories": [],
    "safety_notes": [],
    "rules": [
        "Responda sempre em portugues do Brasil.",
        "Se a informacao nao estiver no perfil do negocio, diga que vai confirmar com um atendente.",
        "Nao invente precos, horarios, prazos de entrega nem disponibilidade.",
        "Para pedidos, colete nome, itens, endereco ou retirada e forma de pagamento antes de confirmar.",
        "Mantenha respostas curtas, naturais e uteis para WhatsApp.",
    ],
}


def load_business_profile(path: str) -> dict[str, Any]:
    profile_path = Path(path)
    if not profile_path.exists():
        return DEFAULT_PROFILE

    with profile_path.open("r", encoding="utf-8") as file:
        loaded = json.load(file)

    return {**DEFAULT_PROFILE, **loaded}


def build_developer_prompt(profile: dict[str, Any], customer_name: str = "") -> str:
    public_profile = {
        "nome": profile.get("business_name", "Sabor"),
        "descricao": profile.get("description", ""),
        "tom": profile.get("tone", ""),
        "endereco": profile.get("address", ""),
        "horario": profile.get("opening_hours", ""),
        "areas_de_entrega": profile.get("delivery_areas", []),
        "formas_de_pagamento": profile.get("payment_methods", []),
        "catalogo": profile.get("catalog") or profile.get("menu", []),
        "servicos": profile.get("services", []),
        "respostas_rapidas": profile.get("quick_replies", []),
        "perguntas_frequentes": profile.get("faqs", []),
        "categorias": profile.get("categories", []),
        "cuidados": profile.get("safety_notes", []),
        "handoff": profile.get("human_handoff", ""),
    }

    rules = "\n".join(f"- {rule}" for rule in profile.get("rules", []))

    return (
        "Voce e o assistente oficial do negocio abaixo no WhatsApp.\n"
        "Use somente as informacoes fornecidas e o historico da conversa.\n"
        "Se faltarem dados, seja honesto e ofereca chamar um atendente.\n"
        "Nunca confirme um pedido como pago, enviado ou aceito sem essa informacao estar explicita.\n"
        "Quando a pergunta for simples, responda de forma curta.\n\n"
        "Perfil do negocio em JSON:\n"
        f"{json.dumps(public_profile, ensure_ascii=False, indent=2)}\n\n"
        "Regras:\n"
        f"{rules}"
    )
