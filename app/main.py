from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from app.api.routes import router as api_router
from app.db.database import SessionLocal, init_db
from app.services.seed import seed_demo_data
from app.web.routes import router as web_router

app = FastAPI(
    title="SmartDesk AI",
    description="Telegram AI HelpDesk and Support Automation Bot",
    version="1.0.0",
)

app.mount("/static", StaticFiles(directory="static"), name="static")
app.include_router(api_router)
app.include_router(web_router)


@app.on_event("startup")
def on_startup():
    init_db()
    with SessionLocal() as db:
        seed_demo_data(db)


@app.get("/health")
def health():
    return {"status": "ok", "service": "SmartDesk AI"}
