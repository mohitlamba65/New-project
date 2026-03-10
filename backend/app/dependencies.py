from app.domain.interfaces import LLMClient, VectorStoreClient
from app.infra.gemini_client import GeminiAdapter
from app.infra.qdrant_client import QdrantAdapter


def get_llm_client() -> LLMClient:
    return GeminiAdapter()


def get_vector_store() -> VectorStoreClient:
    return QdrantAdapter()
