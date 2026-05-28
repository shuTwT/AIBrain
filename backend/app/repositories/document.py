from typing import Any
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Document, DocumentStatus


class DocumentRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(
        self,
        knowledge_base_id: UUID,
        file_name: str,
        file_size: int,
        file_type: str,
        storage_key: str,
        uploaded_by: UUID,
        metadata: dict[str, Any] | None = None,
    ) -> Document:
        doc = Document(
            knowledge_base_id=knowledge_base_id,
            file_name=file_name,
            file_size=file_size,
            file_type=file_type,
            storage_key=storage_key,
            uploaded_by=uploaded_by,
            metadata=metadata,
        )
        self.db.add(doc)
        await self.db.flush()
        return doc

    async def get_by_id(self, doc_id: UUID) -> Document | None:
        result = await self.db.execute(select(Document).where(Document.id == doc_id))
        return result.scalar_one_or_none()

    async def get_by_knowledge_base(
        self, kb_id: UUID, page: int = 1, page_size: int = 10, status: DocumentStatus | None = None
    ) -> list[Document]:
        offset = (page - 1) * page_size
        query = select(Document).where(Document.knowledge_base_id == kb_id)
        if status:
            query = query.where(Document.status == status)
        result = await self.db.execute(
            query.order_by(Document.created_at.desc()).offset(offset).limit(page_size)
        )
        return list(result.scalars().all())

    async def count_by_knowledge_base(
        self, kb_id: UUID, status: DocumentStatus | None = None
    ) -> int:
        query = select(func.count(Document.id)).where(Document.knowledge_base_id == kb_id)
        if status:
            query = query.where(Document.status == status)
        result = await self.db.execute(query)
        return result.scalar() or 0

    async def update_status(
        self, doc: Document, status: DocumentStatus, error_message: str | None = None
    ) -> Document:
        doc.status = status
        if error_message:
            doc.error_message = error_message
        await self.db.flush()
        return doc

    async def update_chunk_count(self, doc: Document, chunk_count: int) -> Document:
        doc.chunk_count = chunk_count
        await self.db.flush()
        return doc

    async def delete(self, doc: Document) -> None:
        await self.db.delete(doc)
