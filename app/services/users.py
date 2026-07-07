from sqlalchemy.orm import Session
from app.models.models import User


def get_or_create_user(
    db: Session,
    telegram_id: int | None = None,
    username: str | None = None,
    first_name: str | None = None,
) -> User:
    user = None
    if telegram_id is not None:
        user = db.query(User).filter(User.telegram_id == telegram_id).first()

    if user is None:
        user = User(telegram_id=telegram_id, username=username, first_name=first_name)
        db.add(user)
        db.commit()
        db.refresh(user)
        return user

    changed = False
    if username and user.username != username:
        user.username = username
        changed = True
    if first_name and user.first_name != first_name:
        user.first_name = first_name
        changed = True
    if changed:
        db.commit()
        db.refresh(user)
    return user
