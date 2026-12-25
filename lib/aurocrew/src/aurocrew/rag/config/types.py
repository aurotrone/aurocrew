"""Type definitions for RAG configuration."""

from typing import TYPE_CHECKING, TypeAlias

from aurocrew.rag.config.base import BaseRagConfig


if TYPE_CHECKING:
    from aurocrew.rag.chromadb.config import ChromaDBConfig
    from aurocrew.rag.qdrant.config import QdrantConfig

    SupportedProviderConfig: TypeAlias = ChromaDBConfig | QdrantConfig
    RagConfigType: TypeAlias = SupportedProviderConfig
else:
    # At runtime every provider config derives from BaseRagConfig. Naming the
    # concrete classes here would import every provider backend (e.g. chromadb)
    # whenever aurocrew is imported, even when it is not installed or not used.
    SupportedProviderConfig: TypeAlias = BaseRagConfig
    RagConfigType: TypeAlias = BaseRagConfig
