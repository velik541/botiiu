from sqlalchemy.orm import Session
from app.models.models import Ticket, TicketMessage, User


def create_ticket(
    db: Session,
    subject: str,
    message: str,
    user: User | None = None,
    priority: str = "medium",
) -> Ticket:
    ticket = Ticket(
        user_id=user.id if user else None,
        subject=subject[:250],
        status="open",
        priority=priority,
    )
    db.add(ticket)
    db.commit()
    db.refresh(ticket)

    ticket_message = TicketMessage(
        ticket_id=ticket.id,
        sender_type="user" if user else "bot",
        message=message,
    )
    db.add(ticket_message)
    db.commit()
    db.refresh(ticket)
    return ticket


def add_ticket_message(db: Session, ticket: Ticket, sender_type: str, message: str) -> TicketMessage:
    msg = TicketMessage(ticket_id=ticket.id, sender_type=sender_type, message=message)
    db.add(msg)
    if sender_type == "admin":
        ticket.status = "answered"
    db.commit()
    db.refresh(msg)
    return msg


def close_ticket(db: Session, ticket: Ticket) -> Ticket:
    ticket.status = "closed"
    db.commit()
    db.refresh(ticket)
    return ticket
