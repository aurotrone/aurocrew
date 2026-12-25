"""Microsoft embedding providers."""

from aurocrew.rag.embeddings.providers.microsoft.azure import (
    AzureProvider,
)
from aurocrew.rag.embeddings.providers.microsoft.types import (
    AzureProviderConfig,
    AzureProviderSpec,
)


__all__ = [
    "AzureProvider",
    "AzureProviderConfig",
    "AzureProviderSpec",
]
