# SmartDesk AI — Telegram AI HelpDesk & Support Automation Bot

SmartDesk AI is a portfolio-ready Telegram HelpDesk project.  
Users ask questions in Telegram, the bot searches a local knowledge base, and if it cannot find a confident answer it creates a support ticket for an admin.

This project is built to look like a real internal support tool for a small company.

## Features

### Telegram Bot

- `/start` welcome menu
- `/help` command list
- `/ask question` search the knowledge base
- `/new_ticket Subject | Message` create support ticket
- `/my_tickets` show user tickets
- Answer feedback buttons: 👍 / 👎
- Auto-create ticket when confidence is low

### Admin Dashboard

- Login page
- Dashboard stats
- Ticket list
- Ticket details with message history
- Reply to Telegram user from dashboard
- Close ticket
- Knowledge base CRUD
- Users page
- Feedback page

### Backend API

- FastAPI REST API
- SQLite local database
- SQLAlchemy models
- Swagger docs at `/docs`
- Healthcheck endpoint
- API endpoints for articles, tickets, search and stats

### Portfolio / Dev Quality

- Clean Python structure
- Dockerfile
- docker-compose.yml
- GitHub Actions CI
- pytest tests
- `.env.example`
- Makefile
- Simple dark admin UI

## Tech Stack

- Python 3.11+
- FastAPI
- aiogram 3
- SQLAlchemy
- SQLite
- Jinja2
- HTML/CSS
- Docker
- pytest
- GitHub Actions

## Architecture

```mermaid
flowchart TD
    U[Telegram User] --> B[aiogram Telegram Bot]
    B --> S[Knowledge Base Search]
    S --> DB[(SQLite Database)]
    S -->|Low confidence| T[Ticket System]
    A[Admin Dashboard] --> API[FastAPI Backend]
    API --> DB
    A -->|Reply| TG[Telegram SendMessage API]
    TG --> U
```

## Project Structure

```text
app/
  api/          FastAPI API routes
  bot/          Telegram bot handlers
  core/         Settings and config
  db/           Database engine/session
  models/       SQLAlchemy models
  schemas/      Pydantic schemas
  services/     Business logic
  web/          Admin dashboard routes/templates
static/         CSS
 tests/         pytest tests
.github/        GitHub Actions
```

## Local Setup

### 1. Create virtual environment

```bash
python -m venv venv
```

Linux / macOS:

```bash
source venv/bin/activate
```

Windows:

```bash
venv\Scripts\activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Create `.env`

```bash
cp .env.example .env
```

Edit `.env`:

```env
BOT_TOKEN=your_token_from_BotFather
BOT_USERNAME=your_bot_username_without_at
APP_URL=http://127.0.0.1:8000
ADMIN_USERNAME=admin
ADMIN_PASSWORD=admin123
DATABASE_URL=sqlite:///./smartdesk.db
```

### 4. Run backend

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Open:

```text
http://127.0.0.1:8000/admin
```

Default login:

```text
admin / admin123
```

### 5. Run bot

Open a second terminal:

```bash
python -m app.bot.runner
```

Then open your bot in Telegram and send:

```text
/start
```

## Run with Docker

```bash
docker compose up --build
```

Backend:

```text
http://127.0.0.1:8000
```

Admin dashboard:

```text
http://127.0.0.1:8000/admin
```

## Run Tests

```bash
pytest -q
```

## Example Questions

Try these in Telegram:

```text
/ask How to reset password?
/ask Payment failed
/ask Telegram notifications not working
/new_ticket Login problem | I cannot access my account
/my_tickets
```

## What This Project Demonstrates For Employers

- Python backend development
- Telegram bot development
- Database design with SQLAlchemy
- FastAPI REST API
- Admin dashboard with templates
- Support ticket workflow
- Local search / knowledge base logic
- Dockerized deployment
- Automated tests
- CI with GitHub Actions
- Clean project structure

## Important Notes

This project uses local keyword-based search. It does not use paid AI APIs.  
The code is structured so embeddings or LLM-based answers can be added later.

Do not commit real `.env` secrets to GitHub.
