from pydantic import BaseModel, Field


class ArticleCreate(BaseModel):
    title: str = Field(min_length=2, max_length=250)
    category: str = "General"
    tags: str = ""
    content: str = Field(min_length=5)


class ArticleUpdate(ArticleCreate):
    is_active: bool = True


class TicketCreate(BaseModel):
    telegram_id: int | None = None
    username: str | None = None
    subject: str = Field(min_length=2, max_length=250)
    message: str = Field(min_length=2)
    priority: str = "medium"


class TicketReply(BaseModel):
    message: str = Field(min_length=2)


class SearchRequest(BaseModel):
    question: str = Field(min_length=2)
