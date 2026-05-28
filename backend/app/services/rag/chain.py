from typing import Any, AsyncGenerator

from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI

from app.core.config import get_settings
from app.services.vector_store import vector_store

settings = get_settings()

DEFAULT_PROMPT_TEMPLATE = """你是一个企业内部知识库助手。请基于以下检索到的上下文回答用户问题。
如果上下文中没有相关信息，请明确说明，不要编造答案。
回答时请标注引用来源。

---上下文---
{context}

---对话历史---
{history}

---用户问题---
{question}
"""


class RAGChain:
    def __init__(
        self,
        knowledge_base_ids: list[str],
        top_k: int = 5,
        score_threshold: float = 0.7,
        prompt_template: str | None = None,
    ):
        self.knowledge_base_ids = knowledge_base_ids
        self.top_k = top_k
        self.score_threshold = score_threshold
        self.prompt_template = prompt_template or DEFAULT_PROMPT_TEMPLATE

    async def retrieve(self, query_embedding: list[float]) -> list[dict[str, Any]]:
        results = []
        for kb_id in self.knowledge_base_ids:
            collection_name = f"kb_{kb_id}"
            try:
                result = vector_store.query(
                    collection_name=collection_name,
                    query_embeddings=[query_embedding],
                    n_results=self.top_k,
                )
                if result and result.get("documents"):
                    for i, doc in enumerate(result["documents"][0]):
                        metadata = result.get("metadatas", [[]])[0][i] if result.get("metadatas") else {}
                        distance = result.get("distances", [[]])[0][i] if result.get("distances") else 0
                        if distance < (1 - self.score_threshold):
                            results.append(
                                {
                                    "content": doc,
                                    "metadata": metadata,
                                    "score": 1 - distance,
                                    "kb_id": kb_id,
                                }
                            )
            except Exception:
                pass
        return results[: self.top_k]

    def format_context(self, documents: list[dict[str, Any]]) -> str:
        context_parts = []
        for i, doc in enumerate(documents):
            source = doc.get("metadata", {}).get("source", "未知来源")
            context_parts.append(f"[{i + 1}] 来源: {source}\n{doc['content']}")
        return "\n\n---\n\n".join(context_parts)

    def format_history(self, messages: list[dict[str, str]]) -> str:
        if not messages:
            return ""
        history_parts = []
        for msg in messages:
            role = "用户" if msg["role"] == "user" else "助手"
            history_parts.append(f"{role}: {msg['content']}")
        return "\n".join(history_parts)

    async def stream(
        self,
        query: str,
        query_embedding: list[float],
        llm: ChatOpenAI,
        history: list[dict[str, str]] | None = None,
    ) -> AsyncGenerator[str, None]:
        documents = await self.retrieve(query_embedding)
        context = self.format_context(documents)
        formatted_history = self.format_history(history or [])

        prompt = ChatPromptTemplate.from_template(self.prompt_template)
        chain = prompt | llm | StrOutputParser()

        async for chunk in chain.astream(
            {
                "context": context,
                "history": formatted_history,
                "question": query,
            }
        ):
            yield chunk

    async def generate(
        self,
        query: str,
        query_embedding: list[float],
        llm: ChatOpenAI,
        history: list[dict[str, str]] | None = None,
    ) -> tuple[str, list[dict[str, Any]]]:
        documents = await self.retrieve(query_embedding)
        context = self.format_context(documents)
        formatted_history = self.format_history(history or [])

        prompt = ChatPromptTemplate.from_template(self.prompt_template)
        chain = prompt | llm | StrOutputParser()

        response = await chain.ainvoke(
            {
                "context": context,
                "history": formatted_history,
                "question": query,
            }
        )

        return response, documents
