from pathlib import Path

from fastapi import FastAPI, HTTPException, Depends
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.database import get_db
from app.services.provider import (
    get_provider,
    ProviderUnavailableError,
    ProviderRequestError,
    InputBudgetExceededError,
)
from app.services.chat_history import get_messages, get_context, save_exchange
from app.schemas.chat import ChatRequest
from app.routes.auth import router as auth_router
from app.security import get_current_user
from app.models.user import User


app = FastAPI(title="ENOS.AI", version="0.1.0")
app.include_router(auth_router)

provider = get_provider()


@app.get("/health")
def health_check():
    return {"status": "healthy", "service": "ENOS.AI"}


@app.get("/")
def home():
    return FileResponse(Path(__file__).resolve().parent / "static" / "index.html")


@app.get("/chat/history")
def chat_history(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return [
        {"role": m.role, "content": m.content}
        for m in get_messages(db, current_user.id, limit=100)
    ]


@app.post("/chat")
def chat(
    request: ChatRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    try:
        response = provider.generate(
            prompt=request.prompt,
            history=get_context(db, current_user.id),
        )
    except ProviderUnavailableError:
        raise HTTPException(503, "LLM provider is temporarily unavailable")
    except ProviderRequestError:
        raise HTTPException(502, "LLM provider request failed")
    except InputBudgetExceededError:
        raise HTTPException(413, "Input token budget exceeded")

    save_exchange(db, current_user.id, request.prompt, response)
    return {"response": response}