from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from app.core.config import settings


def main_menu() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="❓ Ask question", callback_data="ask_help")],
            [InlineKeyboardButton(text="🎫 Create ticket", callback_data="new_ticket_help")],
            [InlineKeyboardButton(text="📋 My tickets", callback_data="my_tickets")],
            [InlineKeyboardButton(text="🖥 Admin dashboard", url=f"{settings.app_url}/admin")],
        ]
    )


def feedback_keyboard(question_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="👍 Helpful", callback_data=f"rate:{question_id}:up"),
                InlineKeyboardButton(text="👎 Not helpful", callback_data=f"rate:{question_id}:down"),
            ]
        ]
    )
