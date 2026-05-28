from typing import Any

from langchain_openai import ChatOpenAI, OpenAIEmbeddings

from app.core.config import get_settings

settings = get_settings()


class LLMService:
    def __init__(self):
        self.llm = ChatOpenAI(
            base_url=settings.openai_api_base,
            api_key=settings.openai_api_key,
            model=settings.openai_model_name,
            temperature=settings.default_temperature,
            streaming=True,
        )
        self.embeddings = OpenAIEmbeddings(
            base_url=settings.openai_api_base,
            api_key=settings.openai_api_key,
            model=settings.embedding_model_name,
        )

    async def embed_query(self, query: str) -> list[float]:
        return await self.embeddings.aembed_query(query)

    async def embed_documents(self, documents: list[str]) -> list[list[float]]:
        return await self.embeddings.aembed_documents(documents)

    def get_llm(self):
        return self.llm


llm_service = LLMService()
