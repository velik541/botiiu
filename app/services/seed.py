from sqlalchemy.orm import Session
from app.models.models import KnowledgeArticle

DEMO_ARTICLES = [
    {
        "title": "How to reset password",
        "category": "Account",
        "tags": "password login account reset",
        "content": "To reset your password, open the login page, click Forgot password, enter your email, and follow the instructions from the email. If the email does not arrive, check Spam or create a support ticket.",
    },
    {
        "title": "Payment failed",
        "category": "Billing",
        "tags": "payment billing card invoice failed",
        "content": "If your payment failed, check that your card has enough balance, online payments are enabled, and the billing address is correct. You can also try another card or contact support.",
    },
    {
        "title": "Telegram notifications not working",
        "category": "Notifications",
        "tags": "telegram notification alert bot message",
        "content": "First, make sure you started the bot and did not block it. Then check Telegram notification settings. If everything is enabled and you still do not receive messages, create a ticket.",
    },
    {
        "title": "How to contact support",
        "category": "Support",
        "tags": "support help ticket agent contact",
        "content": "You can contact support by creating a ticket in the Telegram bot. Use /new_ticket and describe your issue. An agent can reply from the admin dashboard.",
    },
]


def seed_demo_data(db: Session) -> None:
    count = db.query(KnowledgeArticle).count()
    if count > 0:
        return

    for item in DEMO_ARTICLES:
        db.add(KnowledgeArticle(**item))
    db.commit()
