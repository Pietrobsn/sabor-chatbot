import logging

from dotenv import load_dotenv
from flask import Flask, abort, jsonify, request

from config import load_settings
from services.ai import AIResponder
from services.business import load_business_profile
from services.chatbot import ChatbotEngine
from services.memory import ChatMemory
from services.security import is_valid_meta_signature
from services.whatsapp import WhatsAppClient, extract_incoming_messages


load_dotenv()

settings = load_settings()
business_profile = load_business_profile(settings.business_profile_path)
memory = ChatMemory(settings.db_path)
ai = AIResponder(
    settings.openai_api_key,
    settings.openai_model,
    business_profile,
    settings.ai_max_output_tokens,
)
whatsapp = WhatsAppClient(
    settings.whatsapp_token,
    settings.whatsapp_phone_number_id,
    settings.whatsapp_api_version,
)
chatbot = ChatbotEngine(
    memory,
    ai,
    business_profile,
    settings.ai_enabled,
    settings.static_router_enabled,
    settings.max_history_messages,
)

app = Flask(__name__)
logging.basicConfig(level=logging.INFO)


@app.get("/")
def index():
    return jsonify(
        {
            "app": "Sabor ChatBot",
            "status": "online",
            "webhook": "/webhook",
            "ai_enabled": settings.ai_enabled,
            "ai_configured": ai.is_configured,
            "whatsapp_configured": whatsapp.is_configured,
            "static_router_enabled": settings.static_router_enabled,
        }
    )


@app.get("/health")
def health():
    return jsonify({"ok": True})


@app.post("/chat/test")
def test_chat():
    require_admin()
    payload = request.get_json(silent=True) or {}
    message = str(payload.get("message", "")).strip()
    contact = str(payload.get("contact", "local-test")).strip() or "local-test"
    customer_name = str(payload.get("customer_name", "")).strip()
    persist = bool(payload.get("persist", False))

    if not message:
        return jsonify({"error": "Envie o campo 'message'."}), 400

    reply = chatbot.reply_to_text(contact, message, customer_name, save=persist)
    return jsonify({"reply": reply, "persisted": persist})


@app.get("/profile")
def profile():
    require_admin()
    return jsonify(business_profile)


@app.post("/profile/reload")
def reload_profile():
    require_admin()
    rebuild_chatbot()
    return jsonify({"ok": True, "business_name": business_profile.get("business_name")})


@app.get("/stats")
def stats():
    require_admin()
    return jsonify(memory.get_stats())


@app.get("/messages/recent")
def recent_messages():
    require_admin()
    limit = request.args.get("limit", "20")
    try:
        parsed_limit = max(1, min(100, int(limit)))
    except ValueError:
        parsed_limit = 20

    return jsonify(memory.get_recent_messages(parsed_limit))


@app.get("/webhook")
def verify_webhook():
    mode = request.args.get("hub.mode")
    token = request.args.get("hub.verify_token")
    challenge = request.args.get("hub.challenge", "")

    if mode == "subscribe" and token == settings.verify_token:
        app.logger.info("Webhook verificado pela Meta.")
        return challenge, 200

    app.logger.warning("Tentativa invalida de verificacao do webhook.")
    return "Forbidden", 403


@app.post("/webhook")
def receive_webhook():
    raw_body = request.get_data()
    signature = request.headers.get("X-Hub-Signature-256")

    if not is_valid_meta_signature(raw_body, signature, settings.meta_app_secret):
        app.logger.warning("Assinatura invalida recebida da Meta.")
        return "Forbidden", 403

    payload = request.get_json(silent=True) or {}
    messages = extract_incoming_messages(payload)

    for message in messages:
        handle_message(message)

    return "EVENT_RECEIVED", 200


def handle_message(message):
    if memory.is_processed(message.message_id):
        app.logger.info("Mensagem duplicada ignorada: %s", message.message_id)
        return

    memory.mark_processed(message.message_id)

    if message.message_type != "text" or not message.text:
        reply = (
            "Por enquanto eu consigo entender melhor mensagens em texto. "
            "Pode me mandar sua duvida escrita?"
        )
        memory.add_message(message.contact, "assistant", reply)
    else:
        reply = chatbot.reply_to_text(
            message.contact,
            message.text,
            message.contact_name,
            save=True,
        )

    try:
        whatsapp.mark_as_read(message.message_id)
        whatsapp.send_text(message.contact, reply)
    except Exception:
        app.logger.exception("Falha ao enviar resposta para %s", message.contact)


def require_admin():
    if settings.admin_token and request.headers.get("X-Admin-Token") != settings.admin_token:
        abort(401)


def rebuild_chatbot():
    global ai, business_profile, chatbot

    business_profile = load_business_profile(settings.business_profile_path)
    ai = AIResponder(
        settings.openai_api_key,
        settings.openai_model,
        business_profile,
        settings.ai_max_output_tokens,
    )
    chatbot = ChatbotEngine(
        memory,
        ai,
        business_profile,
        settings.ai_enabled,
        settings.static_router_enabled,
        settings.max_history_messages,
    )


if __name__ == "__main__":
    app.run(host=settings.flask_host, port=settings.port)
