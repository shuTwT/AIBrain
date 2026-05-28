from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, ConfigDict

from app.models.knowledge_base import KBMemberRole, KBStatus


class KnowledgeBaseBase(BaseModel):
    name: str
    description: str | None = None
    icon: str | None = None
    color: str | None = None
    team_id: UUID
    embedding_model: str = "Qwen/Qwen3-Embedding-8B"
    chunk_config: dict[str, Any] = {"chunk_size": 512, "chunk_overlap": 64}
    retrieval_config: dict[str, Any] = {"top_k": 5, "score_threshold": 0.7}
    prompt_template: str | None = None


class KnowledgeBaseCreate(KnowledgeBaseBase):
    pass


class KnowledgeBaseUpdate(BaseModel):
    name: str | None = None
    description: str | None = None
    icon: str | None = None
    color: str | None = None
    chunk_config: dict[str, Any] | None = None
    retrieval_config: dict[str, Any] | None = None
    prompt_template: str | None = None
    status: KBStatus | None = None


class KnowledgeBaseResponse(KnowledgeBaseBase):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    status: KBStatus
    created_by: UUID | None = None
    created_at: datetime
    updated_at: datetime


class KBMemberCreate(BaseModel):
    user_id: UUID
    role: KBMemberRole = KBMemberRole.VIEWER


class KBMemberResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    knowledge_base_id: UUID
    user_id: UUID
    role: KBMemberRole
    created_at: datetime