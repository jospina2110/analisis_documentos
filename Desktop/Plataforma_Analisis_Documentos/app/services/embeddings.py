import hashlib
import math
from abc import ABC, abstractmethod

import ollama

from app.core.config import get_settings

settings = get_settings()


class EmbeddingStrategy(ABC):
    @abstractmethod
    def embed(self, text: str) -> list[float]:
        raise NotImplementedError

    def embed_many(self, texts: list[str]) -> list[list[float]]:
        return [self.embed(text) for text in texts]


class HashEmbeddingStrategy(EmbeddingStrategy):
    _instance: "HashEmbeddingStrategy | None" = None

    def __new__(cls) -> "HashEmbeddingStrategy":
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def embed(self, text: str) -> list[float]:
        normalized_text = " ".join(text.split()).lower().strip()
        vector = [0.0] * settings.embedding_dimensions
        if not normalized_text:
            return vector

        for token in normalized_text.split():
            digest = hashlib.sha256(token.encode("utf-8")).digest()
            for i in range(settings.embedding_dimensions):
                vector[i] += digest[i % len(digest)] / 255.0

        norm = math.sqrt(sum(value * value for value in vector))
        if norm == 0:
            return vector
        return [value / norm for value in vector]


class OllamaEmbeddingStrategy(EmbeddingStrategy):
    _instance: "OllamaEmbeddingStrategy | None" = None
    _model: str = ""

    def __new__(cls) -> "OllamaEmbeddingStrategy":
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._model = settings.ollama_embedding_model
        return cls._instance

    def embed(self, text: str) -> list[float]:
        response = ollama.embed(
            model=self._model,
            input=text,
        )
        return response["embeddings"][0]

    def embed_many(self, texts: list[str]) -> list[list[float]]:
        response = ollama.embed(
            model=self._model,
            input=texts,
        )
        return response["embeddings"]


def get_embedding_provider() -> EmbeddingStrategy:
    try:
        ollama.embed(model=settings.ollama_embedding_model, input="test")
        return OllamaEmbeddingStrategy()
    except Exception:
        return HashEmbeddingStrategy()
