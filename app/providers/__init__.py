"""
Embedding providers for MicroMesh
Phase 2: Hugging Face hosted embeddings
"""

from .hf_text import HFTextEmbeddingProvider
from .hf_image import HFImageEmbeddingProvider

__all__ = [
    "HFTextEmbeddingProvider",
    "HFImageEmbeddingProvider",
]


