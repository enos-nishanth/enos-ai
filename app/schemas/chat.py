from typing import Literal

from pydantic import BaseModel, Field


class ChatMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str


class ChatRequest(BaseModel):
    prompt: str
    conversation_id: int | None = None
    document_name: str = Field(default="", max_length=255)
    document_text: str = Field(default="", max_length=200_000)