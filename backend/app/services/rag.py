from sqlalchemy.orm import Session
from app.domain.types import RetrievedChunk
from app.domain.use_cases import build_prompt, should_fallback
from app.domain.types import GenerationInput
from app.domain.interfaces import LLMClient, VectorStoreClient
from app.models import Message


FALLBACK_RESPONSE = (
    "I want to give you accurate information. I am connecting this query to a Honda representative "
    "for verified details."
)


def retrieve_chunks(user_message: str, llm: LLMClient, vector_store: VectorStoreClient, limit: int = 5) -> list[RetrievedChunk]:
    query_vector = llm.embed(user_message)
    points = vector_store.search(query_vector, limit=limit)
    chunks: list[RetrievedChunk] = []
    for p in points:
        payload = p.payload or {}
        chunks.append(
            RetrievedChunk(
                text=payload.get('text', ''),
                score=float(p.score or 0.0),
                source=str(payload.get('source', 'knowledge_base')),
            )
        )
    return chunks


def generate_grounded_reply(db: Session, conversation_id: int, user_phone: str, user_message: str, llm: LLMClient, vector_store: VectorStoreClient) -> str:

    history_rows = (
        db.query(Message)
        .filter(Message.conversation_id == conversation_id)
        .order_by(Message.id.asc())
        .limit(12)
        .all()
    )
    history = [(r.role, r.body) for r in history_rows]

    chunks = retrieve_chunks(user_message, llm, vector_store)
    if should_fallback(chunks):
        return FALLBACK_RESPONSE

    prompt = build_prompt(
        GenerationInput(
            user_phone=user_phone,
            user_message=user_message,
            history=history,
            chunks=chunks,
        )
    )
    response = llm.generate(prompt)
    return response or FALLBACK_RESPONSE
