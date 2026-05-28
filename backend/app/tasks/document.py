from uuid import UUID

from celery import Celery

from app.core.config import get_settings

settings = get_settings()

celery_app = Celery(
    "rag_tasks",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
)


@celery_app.task
def process_document_task(document_id: str, file_path: str, kb_id: str, chunk_size: int, chunk_overlap: int):
    pass


@celery_app.task
def reindex_knowledge_base_task(kb_id: str):
    pass
