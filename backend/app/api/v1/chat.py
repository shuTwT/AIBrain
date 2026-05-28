import json
import time
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.core.database import get_db
from app.core.deps import get_current_user
from app.models import MessageRole, User
from app.repositories.chat import ChatRepository
from app.repositories.knowledge_base import KnowledgeBaseRepository
from app.schemas import ApiResponse, success
from app.schemas.chat import ChatMessageCreate, ChatMessageResponse, ChatSessionCreate, ChatSessionResponse
from app.services.rag.chain import RAGChain
from app.services.rag.llm import llm_service

router = APIRouter()
settings = get_settings()


@router.post("/sessions")
async def create_chat_session(
    request: ChatSessionCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    repo = ChatRepository(db)
    kb_ids = [str(kb_id) for kb_id in request.knowledge_base_ids]
    session = await repo.create_session(current_user.id, kb_ids, request.title)
    return success(data=ChatSessionResponse.model_validate(session))


@router.get("/sessions")
async def list_chat_sessions(
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    repo = ChatRepository(db)
    sessions = await repo.get_user_sessions(current_user.id, page, page_size)
    total = await repo.count_user_sessions(current_user.id)
    return success(
        data={
            "items": [ChatSessionResponse.model_validate(s) for s in sessions],
            "total": total,
            "page": page,
            "page_size": page_size,
        }
    )


@router.get("/sessions/{session_id}")
async def get_chat_session(
    session_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    repo = ChatRepository(db)
    session = await repo.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    if session.user_id != current_user.id and not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Access denied")

    messages = await repo.get_session_messages(session_id)
    return success(
        data={
            "session": ChatSessionResponse.model_validate(session),
            "messages": [ChatMessageResponse.model_validate(m) for m in messages],
        }
    )


@router.delete("/sessions/{session_id}")
async def delete_chat_session(
    session_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    repo = ChatRepository(db)
    session = await repo.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    if session.user_id != current_user.id and not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Access denied")

    await repo.delete_session(session)
    return success(data={"message": "Session deleted"})


@router.post("/sessions/{session_id}/messages")
async def send_message(
    session_id: UUID,
    request: ChatMessageCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    repo = ChatRepository(db)
    kb_repo = KnowledgeBaseRepository(db)

    session = await repo.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    if session.user_id != current_user.id and not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Access denied")

    kb_ids = session.knowledge_base_ids or []
    for kb_id in kb_ids:
        member = await kb_repo.get_user_permission(UUID(kb_id), current_user.id)
        if not member and not current_user.is_admin:
            raise HTTPException(status_code=403, detail="Access denied to knowledge base")

    await repo.add_message(session_id, MessageRole.USER, request.content)

    messages = await repo.get_session_messages(session_id)
    history = [{"role": m.role.value, "content": m.content} for m in messages[:-1]]

    kb_config = None
    if kb_ids:
        kb = await kb_repo.get_by_id(UUID(kb_ids[0]))
        if kb:
            kb_config = {
                "top_k": kb.retrieval_config.get("top_k", 5),
                "score_threshold": kb.retrieval_config.get("score_threshold", 0.7),
                "prompt_template": kb.prompt_template,
            }

    async def stream_response():
        start_time = time.time()
        full_response = ""
        sources = []

        try:
            query_embedding = await llm_service.embed_query(request.content)

            chain = RAGChain(
                knowledge_base_ids=kb_ids,
                top_k=kb_config.get("top_k", 5) if kb_config else 5,
                score_threshold=kb_config.get("score_threshold", 0.7) if kb_config else 0.7,
                prompt_template=kb_config.get("prompt_template") if kb_config else None,
            )

            async for chunk in chain.stream(
                query=request.content,
                query_embedding=query_embedding,
                llm=llm_service.get_llm(),
                history=history,
            ):
                full_response += chunk
                yield f"data: {json.dumps({'content': chunk})}\n\n"

            documents = await chain.retrieve(query_embedding)
            sources = [
                {
                    "kb_id": doc.get("kb_id"),
                    "content": doc.get("content", "")[:200],
                    "score": doc.get("score"),
                }
                for doc in documents
            ]

            duration_ms = int((time.time() - start_time) * 1000)
            await repo.add_message(
                session_id,
                MessageRole.ASSISTANT,
                full_response,
                sources=sources,
                model_name=settings.openai_model_name,
                duration_ms=duration_ms,
            )

            yield f"data: {json.dumps({'done': True, 'sources': sources})}\n\n"

        except Exception as e:
            yield f"data: {json.dumps({'error': str(e)})}\n\n"

    return StreamingResponse(stream_response(), media_type="text/event-stream")


@router.get("/sessions/{session_id}/export")
async def export_chat_session(
    session_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    repo = ChatRepository(db)
    session = await repo.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    if session.user_id != current_user.id and not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Access denied")

    messages = await repo.get_session_messages(session_id)

    export_content = f"# {session.title or 'Chat Session'}\n\n"
    for msg in messages:
        role = "User" if msg.role == MessageRole.USER else "Assistant"
        export_content += f"## {role}\n{msg.content}\n\n"

    return success(
        data={
            "session_id": str(session_id),
            "format": "markdown",
            "content": export_content,
        }
    )