import httpx
from app.core.config import settings


def send_telegram_message(telegram_id: int, text: str) -> bool:
    """Send message to a Telegram user from sync web/API code.

    Returns False when BOT_TOKEN is missing or Telegram returns an error.
    """
    if not settings.bot_token or settings.bot_token == "PASTE_YOUR_BOT_TOKEN_HERE":
        return False

    url = f"https://api.telegram.org/bot{settings.bot_token}/sendMessage"
    payload = {"chat_id": telegram_id, "text": text, "parse_mode": "HTML"}

    try:
        response = httpx.post(url, json=payload, timeout=10)
        return response.status_code == 200
    except httpx.HTTPError:
        return False
