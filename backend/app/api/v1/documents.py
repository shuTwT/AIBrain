import os
import tempfile
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.core.database import get_db
from app.core.deps import get_current_user
from app.models import DocumentStatus, User
from app.repositories.document import DocumentRepository
from app.repositories.knowledge_base import KnowledgeBaseRepository
from app.schemas import ApiResponse, success
from app.schemas.document import DocumentChunkResponse, DocumentResponse
from app.services.document import document_parser, text_splitter
from app.services.storage import storage_service
from app.services.vector_store import vector_store

router = APIRouter()
settings = get_settings()


@router.get("/knowledge-bases/{kb_id}/documents")
async def list_documents(
    kb_id: UUID,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 10,
    status: DocumentStatus | None = None,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    kb_repo = KnowledgeBaseRepository(db)
    doc_repo = DocumentRepository(db)

    kb = await kb_repo.get_by_id(kb_id)
    if not kb:
        raise HTTPException(status_code=404, detail="Knowledge base not found")

    member = await kb_repo.get_user_permission(kb_id, current_user.id)
    if not member and not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Access denied")

    docs = await doc_repo.get_by_knowledge_base(kb_id, page, page_size, status)
    total = await doc_repo.count_by_knowledge_base(kb_id, status)

    return success(
        data={
            "items": [DocumentResponse.model_validate(doc) for doc in docs],
            "total": total,
            "page": page,
            "page_size": page_size,
        }
    )


@router.post("/knowledge-bases/{kb_id}/documents/upload")
async def upload_document(
    kb_id: UUID,
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    kb_repo = KnowledgeBaseRepository(db)
    doc_repo = DocumentRepository(db)

    kb = await kb_repo.get_by_id(kb_id)
    if not kb:
        raise HTTPException(status_code=404, detail="Knowledge base not found")

    member = await kb_repo.get_user_permission(kb_id, current_user.id)
    if not (member and member.role in ["admin", "editor"]) and not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Access denied")

    file_content = await file.read()
    if len(file_content) > settings.max_file_size_bytes:
        raise HTTPException(status_code=400, detail="File size exceeds limit")

    object_name = f"{kb_id}/{file.filename}"
    storage_service.upload_bytes(file_content, object_name, file.content_type or "application/octet-stream")

    doc = await doc_repo.create(
        knowledge_base_id=kb_id,
        file_name=file.filename or "unknown",
        file_size=len(file_content),
        file_type=file.content_type or "application/octet-stream",
        storage_key=object_name,
        uploaded_by=current_user.id,
    )

    return success(data=DocumentResponse.model_validate(doc))


@router.get("/{document_id}")
async def get_document(
    document_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    doc_repo = DocumentRepository(db)
    kb_repo = KnowledgeBaseRepository(db)

    doc = await doc_repo.get_by_id(document_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")

    member = await kb_repo.get_user_permission(doc.knowledge_base_id, current_user.id)
    if not member and not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Access denied")

    return success(data=DocumentResponse.model_validate(doc))


@router.delete("/{document_id}")
async def delete_document(
    document_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    doc_repo = DocumentRepository(db)
    kb_repo = KnowledgeBaseRepository(db)

    doc = await doc_repo.get_by_id(document_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")

    member = await kb_repo.get_user_permission(doc.knowledge_base_id, current_user.id)
    if not (member and member.role in ["admin", "editor"]) and not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Access denied")

    storage_service.delete_file(doc.storage_key)
    await doc_repo.delete(doc)

    return success(data={"message": "Document deleted"})


@router.post("/{document_id}/reindex")
async def reindex_document(
    document_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    doc_repo = DocumentRepository(db)
    kb_repo = KnowledgeBaseRepository(db)

    doc = await doc_repo.get_by_id(document_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")

    member = await kb_repo.get_user_permission(doc.knowledge_base_id, current_user.id)
    if not (member and member.role == "admin") and not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Access denied")

    await doc_repo.update_status(doc, DocumentStatus.PENDING)
    return success(data={"message": "Reindexing started", "document_id": str(document_id)})


@router.get("/{document_id}/chunks")
async def get_document_chunks(
    document_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    doc_repo = DocumentRepository(db)
    kb_repo = KnowledgeBaseRepository(db)

    doc = await doc_repo.get_by_id(document_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")

    member = await kb_repo.get_user_permission(doc.knowledge_base_id, current_user.id)
    if not member and not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Access denied")

    return success(data={"document_id": str(document_id), "chunks": [], "total": doc.chunk_count})


@router.get("/{document_id}/download")
async def download_document(
    document_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    doc_repo = DocumentRepository(db)
    kb_repo = KnowledgeBaseRepository(db)

    doc = await doc_repo.get_by_id(document_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")

    member = await kb_repo.get_user_permission(doc.knowledge_base_id, current_user.id)
    if not member and not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Access denied")

    download_url = storage_service.get_object_url(doc.storage_key)
    return success(data={"document_id": str(document_id), "download_url": download_url})