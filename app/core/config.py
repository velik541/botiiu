import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()


def _get_bool(name: str, default: bool = False) -> bool:
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


@dataclass(frozen=True)
class Settings:
    app_name: str = "SmartDesk AI"
    bot_token: str = os.getenv("BOT_TOKEN", "")
    bot_username: str = os.getenv("BOT_USERNAME", "")
    app_url: str = os.getenv("APP_URL", "http://127.0.0.1:8000")
    admin_username: str = os.getenv("ADMIN_USERNAME", "admin")
    admin_password: str = os.getenv("ADMIN_PASSWORD", "admin123")
    database_url: str = os.getenv("DATABASE_URL", "sqlite:///./smartdesk.db")
    auto_create_ticket_if_no_answer: bool = _get_bool("AUTO_CREATE_TICKET_IF_NO_ANSWER", True)
    search_confidence_threshold: float = float(os.getenv("SEARCH_CONFIDENCE_THRESHOLD", "0.35"))


settings = Settings()
