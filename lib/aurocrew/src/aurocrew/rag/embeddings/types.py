"""Type definitions for the embeddings module."""

import logging
from typing import Annotated, Any, Final, Literal, TypeAlias

from pydantic import PlainSerializer

from aurocrew.rag.core.base_embeddings_provider import BaseEmbeddingsProvider
from aurocrew.rag.embeddings.providers.aws.types import BedrockProviderSpec
from aurocrew.rag.embeddings.providers.cohere.types import CohereProviderSpec
from aurocrew.rag.embeddings.providers.custom.types import CustomProviderSpec
from aurocrew.rag.embeddings.providers.google.types import (
    GenerativeAiProviderSpec,
    VertexAIProviderSpec,
)
from aurocrew.rag.embeddings.providers.huggingface.types import HuggingFaceProviderSpec
from aurocrew.rag.embeddings.providers.ibm.types import (
    WatsonXProviderSpec,
)
from aurocrew.rag.embeddings.providers.instructor.types import InstructorProviderSpec
from aurocrew.rag.embeddings.providers.jina.types import JinaProviderSpec
from aurocrew.rag.embeddings.providers.microsoft.types import AzureProviderSpec
from aurocrew.rag.embeddings.providers.ollama.types import OllamaProviderSpec
from aurocrew.rag.embeddings.providers.onnx.types import ONNXProviderSpec
from aurocrew.rag.embeddings.providers.openai.types import OpenAIProviderSpec
from aurocrew.rag.embeddings.providers.openclip.types import OpenCLIPProviderSpec
from aurocrew.rag.embeddings.providers.openrouter.types import OpenRouterProviderSpec
from aurocrew.rag.embeddings.providers.oracle.types import OracleProviderSpec
from aurocrew.rag.embeddings.providers.roboflow.types import RoboflowProviderSpec
from aurocrew.rag.embeddings.providers.sentence_transformer.types import (
    SentenceTransformerProviderSpec,
)
from aurocrew.rag.embeddings.providers.text2vec.types import Text2VecProviderSpec
from aurocrew.rag.embeddings.providers.voyageai.types import VoyageAIProviderSpec


logger = logging.getLogger(__name__)

ProviderSpec: TypeAlias = (
    AzureProviderSpec
    | BedrockProviderSpec
    | CohereProviderSpec
    | CustomProviderSpec
    | GenerativeAiProviderSpec
    | HuggingFaceProviderSpec
    | InstructorProviderSpec
    | JinaProviderSpec
    | OllamaProviderSpec
    | ONNXProviderSpec
    | OpenAIProviderSpec
    | OpenCLIPProviderSpec
    | OpenRouterProviderSpec
    | OracleProviderSpec
    | RoboflowProviderSpec
    | SentenceTransformerProviderSpec
    | Text2VecProviderSpec
    | VertexAIProviderSpec
    | VoyageAIProviderSpec
    | WatsonXProviderSpec
)

AllowedEmbeddingProviders = Literal[
    "azure",
    "amazon-bedrock",
    "cohere",
    "custom",
    "google-generativeai",
    "google-vertex",
    "huggingface",
    "instructor",
    "jina",
    "ollama",
    "onnx",
    "openai",
    "openclip",
    "openrouter",
    "oracle",
    "roboflow",
    "sentence-transformer",
    "text2vec",
    "voyageai",
    "watsonx",
]

EmbedderConfig: TypeAlias = (
    ProviderSpec | BaseEmbeddingsProvider[Any] | type[BaseEmbeddingsProvider[Any]]
)

# Settings that hold a credential, in any provider's config. A checkpoint is a plain
# file, so they are left out of it and read from the environment again on restore.
_CREDENTIALS: Final = frozenset(
    {
        "api_key",
        "connection_params",
        "credentials",
        "default_headers",
        "password",
        "projects_token",
        "session",
        "token",
    }
)


def without_credentials(spec: dict[str, Any]) -> dict[str, Any]:
    """An embedder's settings as they are saved, without credentials at any depth."""
    return {
        key: without_credentials(value) if isinstance(value, dict) else value
        for key, value in spec.items()
        if key not in _CREDENTIALS
    }


def _serialize_embedder(value: Any) -> dict[str, Any] | None:
    if value is None:
        return None
    if isinstance(value, dict) and value.get("provider") != "custom":
        return without_credentials(value)
    logger.warning(
        "An embedder that is a class, an instance or a custom callable cannot be "
        "saved in a checkpoint; set it again after restoring."
    )
    return None


SavedEmbedderConfig: TypeAlias = Annotated[
    EmbedderConfig | None,
    PlainSerializer(_serialize_embedder, return_type=dict | None, when_used="json"),
]
