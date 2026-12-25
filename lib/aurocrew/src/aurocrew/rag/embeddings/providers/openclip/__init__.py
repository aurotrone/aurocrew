"""OpenCLIP embedding providers."""

from aurocrew.rag.embeddings.providers.openclip.openclip_provider import (
    OpenCLIPProvider,
)
from aurocrew.rag.embeddings.providers.openclip.types import (
    OpenCLIPProviderConfig,
    OpenCLIPProviderSpec,
)


__all__ = [
    "OpenCLIPProvider",
    "OpenCLIPProviderConfig",
    "OpenCLIPProviderSpec",
]
