from app.domain.types import GenerationInput


SYSTEM_PROMPT = (
    "You are HondaBot for WhatsApp. Answer only using provided business context. "
    "If context is insufficient, say you need to connect a human representative. "
    "Keep responses under 80 words and stay in Honda domain."
)


def chunk_text(text: str, chunk_size: int = 600, overlap: int = 80) -> list[str]:
    clean = " ".join(text.split())
    if not clean:
        return []
    chunks: list[str] = []
    i = 0
    while i < len(clean):
        j = min(i + chunk_size, len(clean))
        chunks.append(clean[i:j])
        if j >= len(clean):
            break
        i = max(0, j - overlap)
    return chunks


def build_prompt(inp: GenerationInput) -> str:
    history_lines = [f"{role}: {body}" for role, body in inp.history[-6:]]
    context_lines = [f"[{idx+1}] {c.text}" for idx, c in enumerate(inp.chunks)]

    parts = [
        SYSTEM_PROMPT,
        "\nConversation history:",
        "\n".join(history_lines) if history_lines else "(none)",
        "\nRetrieved context:",
        "\n".join(context_lines) if context_lines else "(no context)",
        f"\nUser: {inp.user_message}",
        "Assistant:",
    ]
    return "\n".join(parts)


def should_fallback(chunks: list, min_score: float = 0.45) -> bool:
    if not chunks:
        return True
    return max(c.score for c in chunks) < min_score
