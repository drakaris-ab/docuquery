"""Embedding service for generating vector embeddings."""
from sentence_transformers import SentenceTransformer
from typing import List, Union
import torch

from app.core.config import get_settings

settings = get_settings()


class EmbeddingService:
    """Service for generating text embeddings."""

    def __init__(self):
        self.model: SentenceTransformer = None
        self._device = settings.embedding_device

    def load_model(self) -> None:
        """Load the embedding model."""
        if self.model is None:
            self.model = SentenceTransformer(
                settings.embedding_model,
                device=self._device,
            )

    def encode(self, texts: Union[str, List[str]], normalize: bool = True) -> List[List[float]]:
        """Encode texts to embeddings."""
        self.load_model()
        if isinstance(texts, str):
            texts = [texts]
        embeddings = self.model.encode(
            texts,
            normalize_embeddings=normalize,
            convert_to_numpy=True,
            show_progress_bar=False,
        )
        return embeddings.tolist()

    def encode_query(self, query: str) -> List[float]:
        """Encode a single query."""
        return self.encode(query)[0]

    def encode_documents(self, texts: List[str]) -> List[List[float]]:
        """Encode multiple documents."""
        return self.encode(texts)


# Singleton instance
embedding_service = EmbeddingService()
