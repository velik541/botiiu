from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.db.database import Base
from app.services.tickets import add_ticket_message, create_ticket
from app.services.users import get_or_create_user


def make_db():
    engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
    TestingSessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    Base.metadata.create_all(bind=engine)
    return TestingSessionLocal()


def test_create_ticket_with_message():
    db = make_db()
    user = get_or_create_user(db, telegram_id=123, username="tester")
    ticket = create_ticket(db, "Login issue", "I cannot login", user=user)

    assert ticket.id is not None
    assert ticket.status == "open"
    assert len(ticket.messages) == 1


def test_admin_reply_changes_status():
    db = make_db()
    user = get_or_create_user(db, telegram_id=123, username="tester")
    ticket = create_ticket(db, "Login issue", "I cannot login", user=user)
    add_ticket_message(db, ticket, "admin", "Please reset password")

    assert ticket.status == "answered"
