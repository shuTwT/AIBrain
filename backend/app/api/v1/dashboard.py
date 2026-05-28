from datetime import datetime, timedelta, timezone
from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.deps import get_current_user
from app.models import ChatMessage, ChatSession, Document, KnowledgeBase, User
from app.schemas import ApiResponse, success
from app.services.permission import PermissionService

router = APIRouter()


@router.get("/stats")
async def get_dashboard_stats(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    perm_service = PermissionService(db)
    accessible_kb_ids = await perm_service.get_user_accessible_kb_ids(current_user)

    if current_user.is_admin:
        kb_count_result = await db.execute(select(func.count(KnowledgeBase.id)))
        doc_count_result = await db.execute(select(func.count(Document.id)))
        session_count_result = await db.execute(select(func.count(ChatSession.id)))
    else:
        kb_count_result = await db.execute(
            select(func.count(KnowledgeBase.id)).where(KnowledgeBase.id.in_(accessible_kb_ids))
        )
        doc_count_result = await db.execute(
            select(func.count(Document.id)).where(Document.knowledge_base_id.in_(accessible_kb_ids))
        )
        session_count_result = await db.execute(
            select(func.count(ChatSession.id)).where(ChatSession.user_id == current_user.id)
        )

    week_ago = datetime.now(timezone.utc) - timedelta(days=7)
    if current_user.is_admin:
        weekly_result = await db.execute(
            select(func.count(ChatSession.id)).where(ChatSession.created_at >= week_ago)
        )
    else:
        weekly_result = await db.execute(
            select(func.count(ChatSession.id)).where(
                ChatSession.user_id == current_user.id, ChatSession.created_at >= week_ago
            )
        )

    return success(
        data={
            "total_knowledge_bases": kb_count_result.scalar() or 0,
            "total_documents": doc_count_result.scalar() or 0,
            "total_sessions": session_count_result.scalar() or 0,
            "weekly_sessions": weekly_result.scalar() or 0,
        }
    )


@router.get("/trends")
async def get_dashboard_trends(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    perm_service = PermissionService(db)
    accessible_kb_ids = await perm_service.get_user_accessible_kb_ids(current_user)

    thirty_days_ago = datetime.now(timezone.utc) - timedelta(days=30)
    daily_sessions = []

    for i in range(30):
        day_start = thirty_days_ago + timedelta(days=i)
        day_end = day_start + timedelta(days=1)

        if current_user.is_admin:
            result = await db.execute(
                select(func.count(ChatSession.id)).where(
                    ChatSession.created_at >= day_start, ChatSession.created_at < day_end
                )
            )
        else:
            result = await db.execute(
                select(func.count(ChatSession.id)).where(
                    ChatSession.user_id == current_user.id,
                    ChatSession.created_at >= day_start,
                    ChatSession.created_at < day_end,
                )
            )
        daily_sessions.append({"date": day_start.strftime("%Y-%m-%d"), "count": result.scalar() or 0})

    kb_doc_distribution = []
    if accessible_kb_ids:
        result = await db.execute(
            select(KnowledgeBase.name, func.count(Document.id))
            .join(Document, KnowledgeBase.id == Document.knowledge_base_id, isouter=True)
            .where(KnowledgeBase.id.in_(accessible_kb_ids))
            .group_by(KnowledgeBase.id, KnowledgeBase.name)
            .order_by(func.count(Document.id).desc())
            .limit(10)
        )
        for row in result.all():
            kb_doc_distribution.append({"name": row[0], "count": row[1]})

    week_ago = datetime.now(timezone.utc) - timedelta(days=7)
    hot_questions_result = await db.execute(
        select(ChatMessage.content, func.count(ChatMessage.id).label("count"))
        .where(
            ChatMessage.role == "user",
            ChatMessage.created_at >= week_ago,
        )
        .group_by(ChatMessage.content)
        .order_by(func.count(ChatMessage.id).desc())
        .limit(10)
    )
    hot_questions = [{"question": row[0][:100], "count": row[1]} for row in hot_questions_result.all()]

    return success(
        data={
            "daily_sessions": daily_sessions,
            "kb_document_distribution": kb_doc_distribution,
            "hot_questions": hot_questions,
        }
    )
