from typing import Any
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import KnowledgeBase, KBMember, KBStatus, Team, User


class KnowledgeBaseRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(
        self,
        name: str,
        team_id: UUID,
        user_id: UUID,
        description: str | None = None,
        icon: str | None = None,
        color: str | None = None,
        embedding_model: str = "Qwen/Qwen3-Embedding-8B",
        chunk_config: dict[str, Any] | None = None,
        retrieval_config: dict[str, Any] | None = None,
        prompt_template: str | None = None,
    ) -> KnowledgeBase:
        kb = KnowledgeBase(
            name=name,
            description=description,
            icon=icon,
            color=color,
            team_id=team_id,
            embedding_model=embedding_model,
            chunk_config=chunk_config or {"chunk_size": 512, "chunk_overlap": 64},
            retrieval_config=retrieval_config or {"top_k": 5, "score_threshold": 0.7},
            prompt_template=prompt_template,
            created_by=user_id,
        )
        self.db.add(kb)
        await self.db.flush()
        return kb

    async def get_by_id(self, kb_id: UUID) -> KnowledgeBase | None:
        result = await self.db.execute(select(KnowledgeBase).where(KnowledgeBase.id == kb_id))
        return result.scalar_one_or_none()

    async def get_by_team(self, team_id: UUID, page: int = 1, page_size: int = 10) -> list[KnowledgeBase]:
        offset = (page - 1) * page_size
        result = await self.db.execute(
            select(KnowledgeBase)
            .where(KnowledgeBase.team_id == team_id)
            .order_by(KnowledgeBase.created_at.desc())
            .offset(offset)
            .limit(page_size)
        )
        return list(result.scalars().all())

    async def get_user_accessible(self, user_id: UUID, page: int = 1, page_size: int = 10) -> list[KnowledgeBase]:
        offset = (page - 1) * page_size
        result = await self.db.execute(
            select(KnowledgeBase)
            .join(KBMember)
            .where(KBMember.user_id == user_id)
            .where(KnowledgeBase.status == KBStatus.ACTIVE)
            .order_by(KnowledgeBase.created_at.desc())
            .offset(offset)
            .limit(page_size)
        )
        return list(result.scalars().all())

    async def count_by_team(self, team_id: UUID) -> int:
        result = await self.db.execute(
            select(func.count(KnowledgeBase.id)).where(KnowledgeBase.team_id == team_id)
        )
        return result.scalar() or 0

    async def count_user_accessible(self, user_id: UUID) -> int:
        result = await self.db.execute(
            select(func.count(KnowledgeBase.id))
            .join(KBMember)
            .where(KBMember.user_id == user_id)
            .where(KnowledgeBase.status == KBStatus.ACTIVE)
        )
        return result.scalar() or 0

    async def update(self, kb: KnowledgeBase, **kwargs: Any) -> KnowledgeBase:
        for key, value in kwargs.items():
            if value is not None:
                setattr(kb, key, value)
        await self.db.flush()
        return kb

    async def delete(self, kb: KnowledgeBase) -> None:
        await self.db.delete(kb)

    async def add_member(self, kb_id: UUID, user_id: UUID, role: str = "viewer") -> KBMember:
        member = KBMember(knowledge_base_id=kb_id, user_id=user_id, role=role)
        self.db.add(member)
        await self.db.flush()
        return member

    async def remove_member(self, kb_id: UUID, user_id: UUID) -> None:
        result = await self.db.execute(
            select(KBMember).where(
                KBMember.knowledge_base_id == kb_id, KBMember.user_id == user_id
            )
        )
        member = result.scalar_one_or_none()
        if member:
            await self.db.delete(member)

    async def get_members(self, kb_id: UUID) -> list[KBMember]:
        result = await self.db.execute(
            select(KBMember).where(KBMember.knowledge_base_id == kb_id)
        )
        return list(result.scalars().all())

    async def get_user_permission(self, kb_id: UUID, user_id: UUID) -> KBMember | None:
        result = await self.db.execute(
            select(KBMember).where(
                KBMember.knowledge_base_id == kb_id, KBMember.user_id == user_id
            )
        )
        return result.scalar_one_or_none()
