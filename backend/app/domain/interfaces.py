from typing import Protocol

class LLMClient(Protocol):
    def generate(self, prompt: str) -> str:
        ...

    def embed(self, text: str) -> list[float]:
        ...

class VectorStoreClient(Protocol):
    def upsert_chunk(self, vector_id: str, vector: list[float], payload: dict) -> None:
        ...

    def search(self, vector: list[float], limit: int = 5) -> list:
        ...
