from datetime import datetime, timezone
from typing import Any
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import ChatMessage, ChatSession, MessageRole


class ChatRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_session(
        self, user_id: UUID, knowledge_base_ids: list[str], title: str | None = None
    ) -> ChatSession:
        session = ChatSession(
            user_id=user_id,
            knowledge_base_ids=knowledge_base_ids,
            title=title,
        )
        self.db.add(session)
        await self.db.flush()
        return session

    async def get_session(self, session_id: UUID) -> ChatSession | None:
        result = await self.db.execute(select(ChatSession).where(ChatSession.id == session_id))
        return result.scalar_one_or_none()

    async def get_user_sessions(
        self, user_id: UUID, page: int = 1, page_size: int = 20
    ) -> list[ChatSession]:
        offset = (page - 1) * page_size
        result = await self.db.execute(
            select(ChatSession)
            .where(ChatSession.user_id == user_id)
            .order_by(ChatSession.updated_at.desc())
            .offset(offset)
            .limit(page_size)
        )
        return list(result.scalars().all())

    async def count_user_sessions(self, user_id: UUID) -> int:
        result = await self.db.execute(
            select(func.count(ChatSession.id)).where(ChatSession.user_id == user_id)
        )
        return result.scalar() or 0

    async def update_session_title(self, session: ChatSession, title: str) -> ChatSession:
        session.title = title
        session.updated_at = datetime.now(timezone.utc)
        await self.db.flush()
        return session

    async def delete_session(self, session: ChatSession) -> None:
        await self.db.delete(session)

    async def add_message(
        self,
        session_id: UUID,
        role: MessageRole,
        content: str,
        sources: list[dict[str, Any]] | None = None,
        model_name: str | None = None,
        token_usage: dict[str, int] | None = None,
        duration_ms: int | None = None,
    ) -> ChatMessage:
        message = ChatMessage(
            session_id=session_id,
            role=role,
            content=content,
            sources=sources,
            model_name=model_name,
            token_usage=token_usage,
            duration_ms=duration_ms,
        )
        self.db.add(message)
        await self.db.flush()
        return message

    async def get_session_messages(self, session_id: UUID) -> list[ChatMessage]:
        result = await self.db.execute(
            select(ChatMessage)
            .where(ChatMessage.session_id == session_id)
            .order_by(ChatMessage.created_at.asc())
        )
        return list(result.scalars().all())
