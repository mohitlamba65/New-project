import logging
from google import genai
from app.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


class GeminiAdapter:
    def __init__(self) -> None:
        self.client = genai.Client(api_key=settings.gemini_api_key)

    def generate(self, prompt: str) -> str:
        response = self.client.models.generate_content(model=settings.gemini_model, contents=prompt)
        text = getattr(response, 'text', None)
        return (text or '').strip()

    def embed(self, text: str) -> list[float]:
        try:
            result = self.client.models.embed_content(
                model=settings.gemini_embed_model,
                contents=text,
            )
            emb = result.embeddings[0].values
            return list(emb)
        except Exception as exc:
            logger.warning('Embedding failed, falling back to deterministic vector: %s', exc)
            return self._fallback_embedding(text)

    @staticmethod
    def _fallback_embedding(text: str, dims: int = 128) -> list[float]:
        values = [0.0] * dims
        for idx, ch in enumerate(text.encode('utf-8')):
            values[idx % dims] += float(ch) / 255.0
        norm = sum(v * v for v in values) ** 0.5 or 1.0
        return [v / norm for v in values]
