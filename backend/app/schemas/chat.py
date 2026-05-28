from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, ConfigDict

from app.models.chat import MessageRole


class ChatSessionCreate(BaseModel):
    knowledge_base_ids: list[UUID] = []
    title: str | None = None


class ChatSessionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    user_id: UUID
    title: str | None = None
    knowledge_base_ids: list[str] | None = None
    created_at: datetime
    updated_at: datetime


class ChatMessageCreate(BaseModel):
    content: str


class ChatMessageResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    session_id: UUID
    role: MessageRole
    content: str
    sources: list[dict[str, Any]] | None = None
    model_name: str | None = None
    token_usage: dict[str, int] | None = None
    duration_ms: int | None = None
    created_at: datetime