from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.db.database import Base
from app.models.models import KnowledgeArticle
from app.services.search import search_knowledge_base, tokenize


def make_db():
    engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
    TestingSessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    Base.metadata.create_all(bind=engine)
    return TestingSessionLocal()


def test_tokenize_removes_stop_words():
    tokens = tokenize("How to reset my password?")
    assert "reset" in tokens
    assert "password" in tokens
    assert "to" not in tokens


def test_search_finds_best_article():
    db = make_db()
    db.add(KnowledgeArticle(title="Reset password", category="Account", tags="login password", content="Click forgot password."))
    db.add(KnowledgeArticle(title="Payment failed", category="Billing", tags="card invoice", content="Check your card."))
    db.commit()

    result = search_knowledge_base(db, "I need to reset password")
    assert result.article is not None
    assert result.article.title == "Reset password"
    assert result.confidence > 0
