import argparse
from pathlib import Path
import sys

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from config import load_settings
from services.ai import AIResponder
from services.business import load_business_profile
from services.chatbot import ChatbotEngine
from services.memory import ChatMemory


def main() -> int:
    parser = argparse.ArgumentParser(description="Testa o chatbot sem WhatsApp.")
    parser.add_argument("message", nargs="*", help="Mensagem para o bot.")
    parser.add_argument("--contact", default="terminal-test", help="Contato usado na memoria.")
    parser.add_argument("--name", default="", help="Nome do cliente.")
    parser.add_argument("--persist", action="store_true", help="Salva a conversa no SQLite.")
    args = parser.parse_args()

    message = " ".join(args.message).strip()
    if not message:
        message = input("Voce: ").strip()

    if not message:
        print("Envie uma mensagem para testar.")
        return 1

    load_dotenv(ROOT / ".env")
    settings = load_settings()
    profile = load_business_profile(settings.business_profile_path)
    memory = ChatMemory(settings.db_path)
    ai = AIResponder(
        settings.openai_api_key,
        settings.openai_model,
        profile,
        settings.ai_max_output_tokens,
    )
    chatbot = ChatbotEngine(
        memory,
        ai,
        profile,
        settings.ai_enabled,
        settings.static_router_enabled,
        settings.max_history_messages,
    )

    reply = chatbot.reply_to_text(args.contact, message, args.name, save=args.persist)
    print(f"Bot: {reply}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
