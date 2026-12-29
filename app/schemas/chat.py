from pydantic import BaseModel, Field
from typing import Literal


class ChatMessage(BaseModel):

    role: Literal["user", "assistant"]
    content: str


class ChatRequest(BaseModel):

    prompt: str
    history: list[ChatMessage] = Field(default_factory=list)