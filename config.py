from dataclasses import dataclass
import os


def _int_env(name: str, default: int) -> int:
    value = os.getenv(name)
    if value is None:
        return default

    try:
        return int(value)
    except ValueError:
        return default


@dataclass(frozen=True)
class Settings:
    flask_host: str
    port: int
    verify_token: str
    whatsapp_token: str
    whatsapp_phone_number_id: str
    whatsapp_api_version: str
    meta_app_secret: str
    openai_api_key: str
    ai_enabled: bool
    openai_model: str
    ai_max_output_tokens: int
    static_router_enabled: bool
    business_profile_path: str
    db_path: str
    max_history_messages: int
    admin_token: str


def _bool_env(name: str, default: bool) -> bool:
    value = os.getenv(name)
    if value is None:
        return default

    return value.strip().lower() in {"1", "true", "yes", "on", "sim"}


def load_settings() -> Settings:
    return Settings(
        flask_host=os.getenv("FLASK_HOST", "0.0.0.0"),
        port=_int_env("PORT", 5000),
        verify_token=os.getenv("VERIFY_TOKEN", "troque-por-um-token-secreto"),
        whatsapp_token=os.getenv("WHATSAPP_TOKEN", ""),
        whatsapp_phone_number_id=os.getenv("WHATSAPP_PHONE_NUMBER_ID", ""),
        whatsapp_api_version=os.getenv("WHATSAPP_API_VERSION", "v25.0"),
        meta_app_secret=os.getenv("META_APP_SECRET", ""),
        openai_api_key=os.getenv("OPENAI_API_KEY", ""),
        ai_enabled=_bool_env("AI_ENABLED", False),
        openai_model=os.getenv("OPENAI_MODEL", "gpt-5.4-nano"),
        ai_max_output_tokens=_int_env("AI_MAX_OUTPUT_TOKENS", 280),
        static_router_enabled=_bool_env("STATIC_ROUTER_ENABLED", True),
        business_profile_path=os.getenv(
            "BUSINESS_PROFILE_PATH", "data/business_profile.json"
        ),
        db_path=os.getenv("DB_PATH", "data/chatbot.sqlite3"),
        max_history_messages=_int_env("MAX_HISTORY_MESSAGES", 6),
        admin_token=os.getenv("ADMIN_TOKEN", ""),
    )
