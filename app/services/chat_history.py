from sqlalchemy import func, select, or_
from sqlalchemy.orm import Session

from app.models.conversation import Conversation
from app.models.message import Message
from app.schemas.chat import ChatMessage

MAX_HISTORY_MESSAGES = 20
MAX_HISTORY_CHARS = 6000  # rough limit to stay within the input token budget


def get_messages(db: Session, conversation_id: int, limit: int) -> list[Message]:
    """Latest messages of one conversation, oldest first."""
    query = (
        select(Message)
        .where(Message.conversation_id == conversation_id)
        .order_by(Message.id.desc())
        .limit(limit)
    )
    return list(reversed(db.scalars(query).all()))


def get_context(db: Session, conversation_id: int) -> list[ChatMessage]:
    """Recent messages to send to the model."""
    context = []
    size = 0
    for message in reversed(get_messages(db, conversation_id, MAX_HISTORY_MESSAGES)):
        size += len(message.content)
        if size > MAX_HISTORY_CHARS:
            break
        context.append(ChatMessage(role=message.role, content=message.content))
    context.reverse()
    return context


def save_exchange(
    db: Session, user_id: int, conversation_id: int | None, prompt: str, reply: str
) -> int:
    """Saves both messages, creating the conversation on its first exchange."""
    if conversation_id is None:
        conversation = Conversation(user_id=user_id, title=prompt[:60])
        db.add(conversation)
        db.flush()
        conversation_id = conversation.id
    else:
        db.get(Conversation, conversation_id).updated_at = func.now()

    for role, content in (("user", prompt), ("assistant", reply)):
        db.add(Message(user_id=user_id, conversation_id=conversation_id,
                       role=role, content=content))
    db.commit()
    return conversation_id


def search_past_chats(db: Session, user_id: int, query: str) -> list[dict]:
    statement = select(Message).where(Message.user_id == user_id)
    words = query.split()[:5]
    if words:
        statement = statement.where(
            or_(*[Message.content.contains(w, autoescape=True) for w in words])
        )
    statement = statement.order_by(Message.id.desc()).limit(6)
    return [
        {"role": m.role, "content": m.content[:300]}
        for m in db.scalars(statement)
    ]

SEARCH_TOOL = {
    "type": "function",
    "function": {
        "name": "search_past_chats",
        "description": "Search the user's earlier chats. Use when they refer to something discussed before.",
        "parameters": {
            "type": "object",
            "properties": {"query": {"type": "string", "description": "Keywords to search for"}},
            "required": ["query"],
        },
    },
}