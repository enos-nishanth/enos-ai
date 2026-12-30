from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.memory import Memory

MAX_MEMORIES = 15  # keeps the system prompt small


def get_memories(db: Session, user_id: int) -> list[Memory]:
    query = select(Memory).where(Memory.user_id == user_id).order_by(Memory.id)
    return list(db.scalars(query))


def save_memory(db: Session, user_id: int, fact: str) -> str:
    fact = fact.strip()[:150]
    memories = get_memories(db, user_id)
    if not fact or any(m.content.lower() == fact.lower() for m in memories):
        return "Nothing new to save"
    if len(memories) >= MAX_MEMORIES:
        return "Memory is full. Ask the user to delete one in the sidebar."
    db.add(Memory(user_id=user_id, content=fact))
    db.commit()
    return "Saved"