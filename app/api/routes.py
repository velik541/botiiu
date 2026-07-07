from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.models.models import KnowledgeArticle, Ticket, TicketMessage
from app.schemas.api import ArticleCreate, ArticleUpdate, SearchRequest, TicketCreate, TicketReply
from app.services.search import search_knowledge_base
from app.services.tickets import add_ticket_message, create_ticket
from app.services.telegram import send_telegram_message
from app.services.users import get_or_create_user

router = APIRouter(prefix="/api", tags=["api"])


@router.get("/services")
def api_info():
    return {"name": "SmartDesk AI", "type": "Telegram HelpDesk Bot", "status": "ok"}


@router.get("/articles")
def list_articles(db: Session = Depends(get_db)):
    articles = db.query(KnowledgeArticle).order_by(KnowledgeArticle.id.desc()).all()
    return articles


@router.post("/articles")
def create_article(payload: ArticleCreate, db: Session = Depends(get_db)):
    article = KnowledgeArticle(**payload.model_dump())
    db.add(article)
    db.commit()
    db.refresh(article)
    return article


@router.put("/articles/{article_id}")
def update_article(article_id: int, payload: ArticleUpdate, db: Session = Depends(get_db)):
    article = db.get(KnowledgeArticle, article_id)
    if not article:
        raise HTTPException(status_code=404, detail="Article not found")

    for key, value in payload.model_dump().items():
        setattr(article, key, value)
    db.commit()
    db.refresh(article)
    return article


@router.delete("/articles/{article_id}")
def delete_article(article_id: int, db: Session = Depends(get_db)):
    article = db.get(KnowledgeArticle, article_id)
    if not article:
        raise HTTPException(status_code=404, detail="Article not found")
    db.delete(article)
    db.commit()
    return {"deleted": True}


@router.post("/search")
def search(payload: SearchRequest, db: Session = Depends(get_db)):
    result = search_knowledge_base(db, payload.question)
    return {
        "article_id": result.article.id if result.article else None,
        "title": result.article.title if result.article else None,
        "confidence": result.confidence,
        "answer": result.answer,
    }


@router.get("/tickets")
def list_tickets(db: Session = Depends(get_db)):
    tickets = db.query(Ticket).order_by(Ticket.id.desc()).all()
    return tickets


@router.post("/tickets")
def api_create_ticket(payload: TicketCreate, db: Session = Depends(get_db)):
    user = None
    if payload.telegram_id:
        user = get_or_create_user(db, telegram_id=payload.telegram_id, username=payload.username)
    ticket = create_ticket(db, payload.subject, payload.message, user=user, priority=payload.priority)
    return ticket


@router.get("/tickets/{ticket_id}")
def get_ticket(ticket_id: int, db: Session = Depends(get_db)):
    ticket = db.get(Ticket, ticket_id)
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    return ticket


@router.post("/tickets/{ticket_id}/reply")
def reply_ticket(ticket_id: int, payload: TicketReply, db: Session = Depends(get_db)):
    ticket = db.get(Ticket, ticket_id)
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")

    add_ticket_message(db, ticket, "admin", payload.message)
    sent = False
    if ticket.user and ticket.user.telegram_id:
        sent = send_telegram_message(
            ticket.user.telegram_id,
            f"💬 <b>Support reply for ticket #{ticket.id}</b>\n\n{payload.message}",
        )
    return {"ok": True, "telegram_sent": sent}


@router.get("/stats")
def stats(db: Session = Depends(get_db)):
    total_tickets = db.query(Ticket).count()
    open_tickets = db.query(Ticket).filter(Ticket.status == "open").count()
    answered_tickets = db.query(Ticket).filter(Ticket.status == "answered").count()
    articles = db.query(KnowledgeArticle).count()
    messages = db.query(TicketMessage).count()
    return {
        "total_tickets": total_tickets,
        "open_tickets": open_tickets,
        "answered_tickets": answered_tickets,
        "articles": articles,
        "messages": messages,
    }
