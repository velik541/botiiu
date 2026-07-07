from aiogram import F, Router
from aiogram.filters import Command, CommandStart
from aiogram.types import CallbackQuery, Message
from app.bot.keyboards import feedback_keyboard, main_menu
from app.core.config import settings
from app.db.database import SessionLocal
from app.models.models import AnswerFeedback, BotQuestion, Ticket
from app.services.search import search_knowledge_base
from app.services.tickets import create_ticket
from app.services.users import get_or_create_user

router = Router()


def command_arg(text: str, command: str) -> str:
    return text.replace(command, "", 1).strip()


@router.message(CommandStart())
async def start(message: Message):
    with SessionLocal() as db:
        get_or_create_user(
            db,
            telegram_id=message.from_user.id,
            username=message.from_user.username,
            first_name=message.from_user.first_name,
        )

    await message.answer(
        "🤖 <b>SmartDesk AI</b>\n\n"
        "I am a demo AI HelpDesk bot for a portfolio project.\n"
        "Ask me a question and I will search the knowledge base.\n"
        "If I do not know the answer, I will create a support ticket.\n\n"
        "Commands:\n"
        "/ask your question\n"
        "/new_ticket subject | message\n"
        "/my_tickets\n"
        "/help",
        reply_markup=main_menu(),
    )


@router.message(Command("help"))
async def help_cmd(message: Message):
    await message.answer(
        "Commands:\n\n"
        "/ask How to reset password?\n"
        "/new_ticket Login problem | I cannot log in to my account\n"
        "/my_tickets\n\n"
        "You can also send a normal message and I will try to answer from the knowledge base."
    )


async def process_question(message: Message, question: str):
    if len(question) < 2:
        await message.answer("Write your question after /ask. Example:\n/ask How to reset password?")
        return

    with SessionLocal() as db:
        user = get_or_create_user(
            db,
            telegram_id=message.from_user.id,
            username=message.from_user.username,
            first_name=message.from_user.first_name,
        )
        result = search_knowledge_base(db, question)
        question_log = BotQuestion(
            user_id=user.id,
            question=question,
            answer=result.answer,
            matched_article_id=result.article.id if result.article else None,
            confidence=int(result.confidence * 100),
        )
        db.add(question_log)
        db.commit()
        db.refresh(question_log)

        if result.article and result.confidence >= settings.search_confidence_threshold:
            await message.answer(
                f"✅ <b>{result.article.title}</b>\n"
                f"Confidence: {int(result.confidence * 100)}%\n\n"
                f"{result.answer}",
                reply_markup=feedback_keyboard(question_log.id),
            )
            return

        if settings.auto_create_ticket_if_no_answer:
            ticket = create_ticket(
                db,
                subject=f"Question from Telegram: {question[:80]}",
                message=question,
                user=user,
                priority="medium",
            )
            question_log.created_ticket_id = ticket.id
            db.commit()
            await message.answer(
                "I could not find a confident answer in the knowledge base.\n\n"
                f"🎫 I created support ticket #{ticket.id}. An agent can reply from the dashboard."
            )
        else:
            await message.answer("I could not find a confident answer. Please create a ticket with /new_ticket.")


@router.message(Command("ask"))
async def ask_cmd(message: Message):
    question = command_arg(message.text or "", "/ask")
    await process_question(message, question)


@router.message(Command("new_ticket"))
async def new_ticket_cmd(message: Message):
    payload = command_arg(message.text or "", "/new_ticket")
    if "|" not in payload:
        await message.answer(
            "Use this format:\n"
            "/new_ticket Subject | Describe your issue"
        )
        return

    subject, body = [part.strip() for part in payload.split("|", 1)]
    if not subject or not body:
        await message.answer("Subject and message cannot be empty.")
        return

    with SessionLocal() as db:
        user = get_or_create_user(
            db,
            telegram_id=message.from_user.id,
            username=message.from_user.username,
            first_name=message.from_user.first_name,
        )
        ticket = create_ticket(db, subject=subject, message=body, user=user, priority="medium")

    await message.answer(f"🎫 Ticket #{ticket.id} created. Support will answer soon.")


@router.message(Command("my_tickets"))
async def my_tickets_cmd(message: Message):
    with SessionLocal() as db:
        user = get_or_create_user(
            db,
            telegram_id=message.from_user.id,
            username=message.from_user.username,
            first_name=message.from_user.first_name,
        )
        tickets = db.query(Ticket).filter(Ticket.user_id == user.id).order_by(Ticket.id.desc()).limit(10).all()

    if not tickets:
        await message.answer("You do not have tickets yet.")
        return

    text = "📋 <b>Your latest tickets</b>\n\n"
    for ticket in tickets:
        text += f"#{ticket.id} · {ticket.status} · {ticket.subject}\n"
    await message.answer(text)


@router.callback_query(F.data == "ask_help")
async def ask_help(callback: CallbackQuery):
    await callback.message.answer("Send your question like this:\n/ask How to reset password?")
    await callback.answer()


@router.callback_query(F.data == "new_ticket_help")
async def new_ticket_help(callback: CallbackQuery):
    await callback.message.answer("Create ticket like this:\n/new_ticket Login problem | I cannot log in")
    await callback.answer()


@router.callback_query(F.data == "my_tickets")
async def my_tickets_callback(callback: CallbackQuery):
    fake_message = callback.message
    fake_message.from_user = callback.from_user
    await my_tickets_cmd(fake_message)
    await callback.answer()


@router.callback_query(F.data.startswith("rate:"))
async def rate_answer(callback: CallbackQuery):
    _, question_id_raw, rating = callback.data.split(":", 2)
    question_id = int(question_id_raw)
    if rating not in {"up", "down"}:
        await callback.answer("Wrong rating")
        return

    with SessionLocal() as db:
        user = get_or_create_user(
            db,
            telegram_id=callback.from_user.id,
            username=callback.from_user.username,
            first_name=callback.from_user.first_name,
        )
        db.add(AnswerFeedback(user_id=user.id, question_id=question_id, rating=rating))
        db.commit()

    await callback.message.answer("Thanks for your feedback!")
    await callback.answer()


@router.message(F.text)
async def plain_text_question(message: Message):
    text = (message.text or "").strip()
    if text.startswith("/"):
        return
    await process_question(message, text)
