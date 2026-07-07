import re
from dataclasses import dataclass
from sqlalchemy.orm import Session
from app.models.models import KnowledgeArticle

STOP_WORDS = {
    "the", "a", "an", "and", "or", "is", "are", "to", "of", "in", "on", "for",
    "как", "что", "где", "это", "и", "или", "в", "на", "по", "для", "с", "у", "я", "ты",
}


@dataclass
class SearchResult:
    article: KnowledgeArticle | None
    confidence: float
    answer: str | None


def tokenize(text: str) -> set[str]:
    words = re.findall(r"[a-zA-Zа-яА-ЯёЁ0-9]{2,}", text.lower())
    return {w for w in words if w not in STOP_WORDS}


def score_article(question: str, article: KnowledgeArticle) -> float:
    query_tokens = tokenize(question)
    if not query_tokens:
        return 0.0

    title_tokens = tokenize(article.title)
    tag_tokens = tokenize(article.tags or "")
    category_tokens = tokenize(article.category or "")
    content_tokens = tokenize(article.content)

    title_hits = len(query_tokens & title_tokens)
    tag_hits = len(query_tokens & tag_tokens)
    category_hits = len(query_tokens & category_tokens)
    content_hits = len(query_tokens & content_tokens)

    weighted_hits = title_hits * 3 + tag_hits * 2 + category_hits * 1.5 + content_hits
    max_possible = max(len(query_tokens) * 3, 1)
    score = min(weighted_hits / max_possible, 1.0)
    return round(score, 3)


def search_knowledge_base(db: Session, question: str) -> SearchResult:
    articles = db.query(KnowledgeArticle).filter(KnowledgeArticle.is_active == True).all()  # noqa: E712
    best_article = None
    best_score = 0.0

    for article in articles:
        score = score_article(question, article)
        if score > best_score:
            best_score = score
            best_article = article

    if best_article is None:
        return SearchResult(article=None, confidence=0.0, answer=None)

    answer = best_article.content.strip()
    return SearchResult(article=best_article, confidence=best_score, answer=answer)
