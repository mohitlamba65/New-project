from dataclasses import dataclass


@dataclass(frozen=True)
class RetrievedChunk:
    text: str
    score: float
    source: str


@dataclass(frozen=True)
class GenerationInput:
    user_phone: str
    user_message: str
    history: list[tuple[str, str]]
    chunks: list[RetrievedChunk]
