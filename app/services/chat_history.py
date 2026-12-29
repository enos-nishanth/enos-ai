from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.message import Message
from app.schemas.chat import ChatMessage

MAX_HISTORY_MESSAGES = 20
MAX_HISTORY_CHARS = 6000  # rough limit to stay within the input token budget


def get_messages(db: Session, user_id: int, limit: int) -> list[Message]:
    """Latest messages of one user, oldest first."""
    query = (
        select(Message)
        .where(Message.user_id == user_id)
        .order_by(Message.id.desc())
        .limit(limit)
    )
    return list(reversed(db.scalars(query).all()))


def get_context(db: Session, user_id: int) -> list[ChatMessage]:
    """Recent messages to send to the model."""
    context = []
    size = 0
    for message in reversed(get_messages(db, user_id, MAX_HISTORY_MESSAGES)):
        size += len(message.content)
        if size > MAX_HISTORY_CHARS:
            break
        context.append(ChatMessage(role=message.role, content=message.content))
    context.reverse()
    return context


def save_exchange(db: Session, user_id: int, prompt: str, reply: str) -> None:
    db.add(Message(user_id=user_id, role="user", content=prompt))
    db.add(Message(user_id=user_id, role="assistant", content=reply))
    db.commit()