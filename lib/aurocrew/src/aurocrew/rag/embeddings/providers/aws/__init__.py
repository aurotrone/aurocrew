"""AWS embedding providers."""

from aurocrew.rag.embeddings.providers.aws.bedrock import BedrockProvider
from aurocrew.rag.embeddings.providers.aws.types import (
    BedrockProviderConfig,
    BedrockProviderSpec,
)


__all__ = [
    "BedrockProvider",
    "BedrockProviderConfig",
    "BedrockProviderSpec",
]
