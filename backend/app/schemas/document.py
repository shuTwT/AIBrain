from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, ConfigDict

from app.models.document import DocumentStatus


class DocumentBase(BaseModel):
    file_name: str
    file_size: int
    file_type: str
    knowledge_base_id: UUID


class DocumentResponse(DocumentBase):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    storage_key: str
    chunk_count: int
    status: DocumentStatus
    error_message: str | None = None
    uploaded_by: UUID | None = None
    metadata: dict[str, Any] | None = None
    created_at: datetime
    updated_at: datetime


class DocumentChunkResponse(BaseModel):
    id: int
    content: str
    metadata: dict[str, Any] | None = None