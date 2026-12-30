from pathlib import Path

from fastapi import FastAPI, HTTPException, Depends
from fastapi.responses import FileResponse
from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.database import get_db
from app.services.provider import (
    get_provider,
    ProviderUnavailableError,
    ProviderRequestError,
    InputBudgetExceededError,
)
from app.services.chat_history import get_messages, get_context, save_exchange
from app.services.chat_search import search_past_chats
from app.services.memory_service import get_memories, save_memory
from app.models.memory import Memory
from app.schemas.chat import ChatRequest
from app.routes.media import router as media_router
from app.services.documents import build_prompt
from app.routes.auth import router as auth_router
from app.security import get_current_user
from app.models.user import User
from app.models.conversation import Conversation
from app.models.message import Message


app = FastAPI(title="ENOS.AI", version="0.1.0")
app.include_router(auth_router)
app.include_router(media_router)

provider = get_provider()


@app.get("/health")
def health_check():
    return {"status": "healthy", "service": "ENOS.AI"}


@app.get("/")
def home():
    return FileResponse(Path(__file__).resolve().parent / "static" / "index.html")


def owned_conversation(db: Session, conversation_id: int, user_id: int) -> Conversation:
    conversation = db.get(Conversation, conversation_id)
    if conversation is None or conversation.user_id != user_id:
        raise HTTPException(404, "Conversation not found")
    return conversation


@app.get("/conversations")
def list_conversations(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    query = (
        select(Conversation)
        .where(Conversation.user_id == current_user.id)
        .order_by(Conversation.updated_at.desc(), Conversation.id.desc())
    )
    return [{"id": c.id, "title": c.title} for c in db.scalars(query)]


@app.get("/conversations/{conversation_id}/messages")
def conversation_messages(
    conversation_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    owned_conversation(db, conversation_id, current_user.id)
    return [
        {"role": m.role, "content": m.content}
        for m in get_messages(db, conversation_id, limit=100)
    ]


@app.delete("/conversations/{conversation_id}", status_code=204)
def delete_conversation(
    conversation_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    conversation = owned_conversation(db, conversation_id, current_user.id)
    db.execute(delete(Message).where(Message.conversation_id == conversation_id))
    db.delete(conversation)
    db.commit()


@app.get("/memories")
def list_memories(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return [{"id": m.id, "content": m.content} for m in get_memories(db, current_user.id)]


@app.delete("/memories/{memory_id}", status_code=204)
def delete_memory(
    memory_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    memory = db.get(Memory, memory_id)
    if memory is None or memory.user_id != current_user.id:
        raise HTTPException(404, "Memory not found")
    db.delete(memory)
    db.commit()


@app.post("/chat")
def chat(
    request: ChatRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    history = []
    if request.conversation_id is not None:
        owned_conversation(db, request.conversation_id, current_user.id)
        history = get_context(db, request.conversation_id)

    prompt = request.prompt
    if request.document_text:
        prompt = build_prompt(prompt, request.document_name, request.document_text)

    try:
        response = provider.generate(
            prompt=prompt,
            history=history,
            search=lambda query: search_past_chats(
                db, current_user.id, query, request.conversation_id
            ),
            memories=[m.content for m in get_memories(db, current_user.id)],
            # no saving while a file is attached, so its text can't plant memories
            save=None if request.document_text else (
                lambda fact: save_memory(db, current_user.id, fact)
            ),
        )
    except ProviderUnavailableError:
        raise HTTPException(503, "LLM provider is temporarily unavailable")
    except ProviderRequestError:
        raise HTTPException(502, "LLM provider request failed")
    except InputBudgetExceededError:
        raise HTTPException(413, "Input token budget exceeded")

    conversation_id = save_exchange(
        db, current_user.id, request.conversation_id, request.prompt, response
    )
    return {"response": response, "conversation_id": conversation_id}