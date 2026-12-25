"""Jina embedding providers."""

from aurocrew.rag.embeddings.providers.jina.jina_provider import JinaProvider
from aurocrew.rag.embeddings.providers.jina.types import (
    JinaProviderConfig,
    JinaProviderSpec,
)


__all__ = [
    "JinaProvider",
    "JinaProviderConfig",
    "JinaProviderSpec",
]
