from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.models.message import Message


def search_past_chats(
    db: Session, user_id: int, query: str, current_id: int | None
) -> list[dict]:
    """Finds matching messages in this user's OTHER chats, newest first."""
    words = [w for w in query.split() if len(w) > 2][:5]
    if not words:
        return []

    statement = select(Message).where(
        Message.user_id == user_id,
        or_(*[Message.content.contains(w, autoescape=True) for w in words]),
    )
    if current_id is not None:
        statement = statement.where(Message.conversation_id != current_id)

    statement = statement.order_by(Message.id.desc()).limit(6)
    results = [
        {"role": m.role, "content": m.content[:300]}
        for m in db.scalars(statement)
      ]
    print(f"SEARCH query={query!r} found={len(results)}", flush=True)
    return results