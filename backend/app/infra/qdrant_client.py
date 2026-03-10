from qdrant_client import QdrantClient
from qdrant_client.http import models as qm
from app.config import get_settings


settings = get_settings()


class QdrantAdapter:
    def __init__(self) -> None:
        self.client = QdrantClient(url=settings.qdrant_url)

    def ensure_collection(self, vector_size: int = 768) -> None:
        collections = self.client.get_collections().collections
        names = {c.name for c in collections}
        if settings.qdrant_collection not in names:
            self.client.create_collection(
                collection_name=settings.qdrant_collection,
                vectors_config=qm.VectorParams(size=vector_size, distance=qm.Distance.COSINE),
            )

    def upsert_chunk(self, vector_id: str, vector: list[float], payload: dict) -> None:
        self.ensure_collection(vector_size=len(vector))
        point = qm.PointStruct(id=vector_id, vector=vector, payload=payload)
        self.client.upsert(collection_name=settings.qdrant_collection, points=[point], wait=True)

    def search(self, vector: list[float], limit: int = 5) -> list:
        self.ensure_collection(vector_size=len(vector))
        return self.client.search(collection_name=settings.qdrant_collection, query_vector=vector, limit=limit)
