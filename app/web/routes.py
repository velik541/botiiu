from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from app.core.config import settings
from app.db.database import get_db
from app.models.models import AnswerFeedback, BotQuestion, KnowledgeArticle, Ticket, TicketMessage, User
from app.services.telegram import send_telegram_message
from app.services.tickets import add_ticket_message
from app.web.auth import AUTH_COOKIE, is_logged_in

router = APIRouter(tags=["web"])
templates = Jinja2Templates(directory="app/web/templates")


def require_login(request: Request):
    if not is_logged_in(request):
        return RedirectResponse("/admin/login", status_code=302)
    return None


@router.get("/", response_class=HTMLResponse)
def index():
    return RedirectResponse("/admin", status_code=302)


@router.get("/admin/login", response_class=HTMLResponse)
def login_page(request: Request):
    return templates.TemplateResponse(request, "login.html", {"error": None})


@router.post("/admin/login", response_class=HTMLResponse)
def login_submit(request: Request, username: str = Form(...), password: str = Form(...)):
    if username == settings.admin_username and password == settings.admin_password:
        response = RedirectResponse("/admin", status_code=302)
        response.set_cookie(AUTH_COOKIE, "logged-in", httponly=True)
        return response

    return templates.TemplateResponse(request, "login.html", {"error": "Wrong username or password"})


@router.get("/admin/logout")
def logout():
    response = RedirectResponse("/admin/login", status_code=302)
    response.delete_cookie(AUTH_COOKIE)
    return response


@router.get("/admin", response_class=HTMLResponse)
def dashboard(request: Request, db: Session = Depends(get_db)):
    redirect = require_login(request)
    if redirect:
        return redirect

    total_tickets = db.query(Ticket).count()
    open_tickets = db.query(Ticket).filter(Ticket.status == "open").count()
    answered_tickets = db.query(Ticket).filter(Ticket.status == "answered").count()
    articles = db.query(KnowledgeArticle).count()
    users = db.query(User).count()
    latest = db.query(Ticket).order_by(Ticket.id.desc()).limit(5).all()

    return templates.TemplateResponse(
        request,
        "dashboard.html",
        {
            "total_tickets": total_tickets,
            "open_tickets": open_tickets,
            "answered_tickets": answered_tickets,
            "articles": articles,
            "users": users,
            "latest": latest,
        },
    )


@router.get("/admin/tickets", response_class=HTMLResponse)
def tickets_page(request: Request, db: Session = Depends(get_db)):
    redirect = require_login(request)
    if redirect:
        return redirect

    tickets = db.query(Ticket).order_by(Ticket.id.desc()).all()
    return templates.TemplateResponse(request, "tickets.html", {"tickets": tickets})


@router.get("/admin/tickets/{ticket_id}", response_class=HTMLResponse)
def ticket_detail(request: Request, ticket_id: int, db: Session = Depends(get_db)):
    redirect = require_login(request)
    if redirect:
        return redirect

    ticket = db.get(Ticket, ticket_id)
    if not ticket:
        return RedirectResponse("/admin/tickets", status_code=302)

    messages = db.query(TicketMessage).filter(TicketMessage.ticket_id == ticket.id).order_by(TicketMessage.id.asc()).all()
    return templates.TemplateResponse(request, "ticket_detail.html", {"ticket": ticket, "messages": messages})


@router.post("/admin/tickets/{ticket_id}/reply")
def ticket_reply(ticket_id: int, message: str = Form(...), db: Session = Depends(get_db)):
    ticket = db.get(Ticket, ticket_id)
    if ticket:
        add_ticket_message(db, ticket, "admin", message)
        if ticket.user and ticket.user.telegram_id:
            send_telegram_message(ticket.user.telegram_id, f"💬 <b>Support reply for ticket #{ticket.id}</b>\n\n{message}")
    return RedirectResponse(f"/admin/tickets/{ticket_id}", status_code=302)


@router.post("/admin/tickets/{ticket_id}/close")
def ticket_close(ticket_id: int, db: Session = Depends(get_db)):
    ticket = db.get(Ticket, ticket_id)
    if ticket:
        ticket.status = "closed"
        db.commit()
    return RedirectResponse(f"/admin/tickets/{ticket_id}", status_code=302)


@router.get("/admin/articles", response_class=HTMLResponse)
def articles_page(request: Request, db: Session = Depends(get_db)):
    redirect = require_login(request)
    if redirect:
        return redirect

    articles = db.query(KnowledgeArticle).order_by(KnowledgeArticle.id.desc()).all()
    return templates.TemplateResponse(request, "articles.html", {"articles": articles})


@router.get("/admin/articles/new", response_class=HTMLResponse)
def article_new_page(request: Request):
    redirect = require_login(request)
    if redirect:
        return redirect

    return templates.TemplateResponse(request, "article_form.html", {"article": None})


@router.post("/admin/articles/new")
def article_new_submit(
    title: str = Form(...),
    category: str = Form("General"),
    tags: str = Form(""),
    content: str = Form(...),
    db: Session = Depends(get_db),
):
    article = KnowledgeArticle(title=title, category=category, tags=tags, content=content, is_active=True)
    db.add(article)
    db.commit()
    return RedirectResponse("/admin/articles", status_code=302)


@router.get("/admin/articles/{article_id}/edit", response_class=HTMLResponse)
def article_edit_page(request: Request, article_id: int, db: Session = Depends(get_db)):
    redirect = require_login(request)
    if redirect:
        return redirect

    article = db.get(KnowledgeArticle, article_id)
    if not article:
        return RedirectResponse("/admin/articles", status_code=302)
    return templates.TemplateResponse(request, "article_form.html", {"article": article})


@router.post("/admin/articles/{article_id}/edit")
def article_edit_submit(
    article_id: int,
    title: str = Form(...),
    category: str = Form("General"),
    tags: str = Form(""),
    content: str = Form(...),
    is_active: str | None = Form(None),
    db: Session = Depends(get_db),
):
    article = db.get(KnowledgeArticle, article_id)
    if article:
        article.title = title
        article.category = category
        article.tags = tags
        article.content = content
        article.is_active = is_active == "on"
        db.commit()
    return RedirectResponse("/admin/articles", status_code=302)


@router.post("/admin/articles/{article_id}/delete")
def article_delete(article_id: int, db: Session = Depends(get_db)):
    article = db.get(KnowledgeArticle, article_id)
    if article:
        db.delete(article)
        db.commit()
    return RedirectResponse("/admin/articles", status_code=302)


@router.get("/admin/users", response_class=HTMLResponse)
def users_page(request: Request, db: Session = Depends(get_db)):
    redirect = require_login(request)
    if redirect:
        return redirect

    users = db.query(User).order_by(User.id.desc()).all()
    return templates.TemplateResponse(request, "users.html", {"users": users})


@router.get("/admin/feedback", response_class=HTMLResponse)
def feedback_page(request: Request, db: Session = Depends(get_db)):
    redirect = require_login(request)
    if redirect:
        return redirect

    feedback = db.query(AnswerFeedback).order_by(AnswerFeedback.id.desc()).limit(100).all()
    questions = {q.id: q for q in db.query(BotQuestion).all()}
    return templates.TemplateResponse(request, "feedback.html", {"feedback": feedback, "questions": questions})
