from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.deps import get_current_user
from app.models import User
from app.repositories.knowledge_base import KnowledgeBaseRepository
from app.schemas import ApiResponse, success
from app.schemas.knowledge_base import (
    KBMemberCreate,
    KBMemberResponse,
    KnowledgeBaseCreate,
    KnowledgeBaseResponse,
    KnowledgeBaseUpdate,
)

router = APIRouter()


@router.get("")
async def list_knowledge_bases(
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 10,
    team_id: UUID | None = None,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    repo = KnowledgeBaseRepository(db)
    if team_id:
        kbs = await repo.get_by_team(team_id, page, page_size)
        total = await repo.count_by_team(team_id)
    else:
        kbs = await repo.get_user_accessible(current_user.id, page, page_size)
        total = await repo.count_user_accessible(current_user.id)

    return success(
        data={
            "items": [KnowledgeBaseResponse.model_validate(kb) for kb in kbs],
            "total": total,
            "page": page,
            "page_size": page_size,
        }
    )


@router.post("")
async def create_knowledge_base(
    request: KnowledgeBaseCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    repo = KnowledgeBaseRepository(db)
    kb = await repo.create(
        name=request.name,
        team_id=request.team_id,
        user_id=current_user.id,
        description=request.description,
        icon=request.icon,
        color=request.color,
        embedding_model=request.embedding_model,
        chunk_config=request.chunk_config,
        retrieval_config=request.retrieval_config,
        prompt_template=request.prompt_template,
    )
    await repo.add_member(kb.id, current_user.id, "admin")
    return success(data=KnowledgeBaseResponse.model_validate(kb))


@router.get("/{kb_id}")
async def get_knowledge_base(
    kb_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    repo = KnowledgeBaseRepository(db)
    kb = await repo.get_by_id(kb_id)
    if not kb:
        raise HTTPException(status_code=404, detail="Knowledge base not found")

    member = await repo.get_user_permission(kb_id, current_user.id)
    if not member and not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Access denied")

    return success(data=KnowledgeBaseResponse.model_validate(kb))


@router.patch("/{kb_id}")
async def update_knowledge_base(
    kb_id: UUID,
    request: KnowledgeBaseUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    repo = KnowledgeBaseRepository(db)
    kb = await repo.get_by_id(kb_id)
    if not kb:
        raise HTTPException(status_code=404, detail="Knowledge base not found")

    member = await repo.get_user_permission(kb_id, current_user.id)
    if not (member and member.role in ["admin", "editor"]) and not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Access denied")

    kb = await repo.update(
        kb,
        name=request.name,
        description=request.description,
        icon=request.icon,
        color=request.color,
        chunk_config=request.chunk_config,
        retrieval_config=request.retrieval_config,
        prompt_template=request.prompt_template,
        status=request.status,
    )
    return success(data=KnowledgeBaseResponse.model_validate(kb))


@router.delete("/{kb_id}")
async def delete_knowledge_base(
    kb_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    repo = KnowledgeBaseRepository(db)
    kb = await repo.get_by_id(kb_id)
    if not kb:
        raise HTTPException(status_code=404, detail="Knowledge base not found")

    member = await repo.get_user_permission(kb_id, current_user.id)
    if not (member and member.role == "admin") and not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Access denied")

    await repo.delete(kb)
    return success(data={"message": "Knowledge base deleted"})


@router.post("/{kb_id}/reindex")
async def reindex_knowledge_base(
    kb_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    repo = KnowledgeBaseRepository(db)
    kb = await repo.get_by_id(kb_id)
    if not kb:
        raise HTTPException(status_code=404, detail="Knowledge base not found")

    member = await repo.get_user_permission(kb_id, current_user.id)
    if not (member and member.role == "admin") and not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Access denied")

    return success(data={"message": "Reindexing started", "kb_id": str(kb_id)})


@router.get("/{kb_id}/members")
async def list_kb_members(
    kb_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    repo = KnowledgeBaseRepository(db)
    kb = await repo.get_by_id(kb_id)
    if not kb:
        raise HTTPException(status_code=404, detail="Knowledge base not found")

    member = await repo.get_user_permission(kb_id, current_user.id)
    if not member and not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Access denied")

    members = await repo.get_members(kb_id)
    return success(data=[KBMemberResponse.model_validate(m) for m in members])


@router.post("/{kb_id}/members")
async def add_kb_member(
    kb_id: UUID,
    request: KBMemberCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    repo = KnowledgeBaseRepository(db)
    kb = await repo.get_by_id(kb_id)
    if not kb:
        raise HTTPException(status_code=404, detail="Knowledge base not found")

    member = await repo.get_user_permission(kb_id, current_user.id)
    if not (member and member.role == "admin") and not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Access denied")

    new_member = await repo.add_member(kb_id, request.user_id, request.role.value)
    return success(data=KBMemberResponse.model_validate(new_member))


@router.delete("/{kb_id}/members/{user_id}")
async def remove_kb_member(
    kb_id: UUID,
    user_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    repo = KnowledgeBaseRepository(db)
    kb = await repo.get_by_id(kb_id)
    if not kb:
        raise HTTPException(status_code=404, detail="Knowledge base not found")

    member = await repo.get_user_permission(kb_id, current_user.id)
    if not (member and member.role == "admin") and not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Access denied")

    await repo.remove_member(kb_id, user_id)
    return success(data={"message": "Member removed"})
