"""
Hugging Face Text Embedding Provider
Uses hosted inference API (no local models)
"""

from huggingface_hub import InferenceClient
import numpy as np
from typing import List, Optional
from fastapi import HTTPException, status
from app.config import settings


class HFTextEmbeddingProvider:
    """
    Text embedding provider using Hugging Face Inference API
    
    Model: sentence-transformers/all-MiniLM-L6-v2
    - Dimension: 384
    - Normalized: L2 norm
    - Hosted: No local computation
    """
    
    MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
    TIMEOUT = 10  # seconds
    
    def __init__(self, api_token: Optional[str] = None):
        """
        Initialize text embedding provider
        
        Args:
            api_token: Hugging Face API token (defaults to settings)
        
        Raises:
            HTTPException: If API token is not configured
        """
        self.api_token = api_token or settings.hf_api_token
        
        if not self.api_token:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=(
                    "HF_API_TOKEN not configured. "
                    "Please set HF_API_TOKEN environment variable. "
                    "Get a free token at https://huggingface.co/settings/tokens"
                )
            )
        
        # Initialize Hugging Face Inference Client
        self.client = InferenceClient(token=self.api_token)
    
    def _normalize_vector(self, vector: List[float]) -> List[float]:
        """
        Normalize vector using L2 norm
        
        Args:
            vector: Raw embedding vector
            
        Returns:
            Normalized embedding vector
        """
        vec_array = np.array(vector)
        norm = np.linalg.norm(vec_array)
        
        if norm == 0:
            return vector  # Return as-is if zero vector
        
        normalized = vec_array / norm
        return normalized.tolist()
    
    def _call_api(self, text: str) -> List[float]:
        """
        Call Hugging Face Inference API
        
        Args:
            text: Text to embed
            
        Returns:
            Raw embedding vector
            
        Raises:
            HTTPException: On API failure
        """
        try:
            # Use the official InferenceClient for feature extraction
            embedding = self.client.feature_extraction(
                text,
                model=self.MODEL_NAME
            )
            
            # Convert to list if numpy array
            if hasattr(embedding, 'tolist'):
                embedding = embedding.tolist()
            
            # Handle nested lists
            if isinstance(embedding, list) and len(embedding) > 0:
                if isinstance(embedding[0], list):
                    embedding = embedding[0]
            
            return embedding
            
        except Exception as e:
            error_msg = str(e).lower()
            
            # Handle rate limiting
            if "rate limit" in error_msg or "429" in error_msg:
                raise HTTPException(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    detail=(
                        "Hugging Face API rate limit exceeded. "
                        "Please wait a moment and try again. "
                        "Consider upgrading to HF Pro for higher limits."
                    )
                )
            
            # Handle model loading
            if "loading" in error_msg or "503" in error_msg:
                raise HTTPException(
                    status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                    detail=(
                        "Hugging Face model is loading. "
                        "Please try again in a few seconds."
                    )
                )
            
            # Handle authentication errors
            if "unauthorized" in error_msg or "401" in error_msg:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail=(
                        "Invalid Hugging Face API token. "
                        "Please check your HF_API_TOKEN configuration."
                    )
                )
            
            # Generic error
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail=f"Hugging Face API error: {str(e)}"
            )
    
    def embed(self, text: str) -> List[float]:
        """
        Generate normalized embedding for text
        
        Args:
            text: Input text to embed
            
        Returns:
            Normalized embedding vector (384 dimensions)
            
        Raises:
            HTTPException: On validation or API failure
        """
        # Validate input
        if not text or not text.strip():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Text input cannot be empty"
            )
        
        # Truncate if too long (model limit is 512 tokens)
        max_chars = 2000  # Rough approximation
        if len(text) > max_chars:
            text = text[:max_chars]
        
        # Get embedding from API
        raw_embedding = self._call_api(text.strip())
        
        # Normalize
        normalized_embedding = self._normalize_vector(raw_embedding)
        
        return normalized_embedding
    
    def embed_batch(self, texts: List[str]) -> List[List[float]]:
        """
        Generate embeddings for multiple texts
        
        Args:
            texts: List of texts to embed
            
        Returns:
            List of normalized embedding vectors
            
        Note: Currently processes sequentially to avoid rate limits
        Future: Could use HF batch API endpoint
        """
        if not texts:
            return []
        
        embeddings = []
        for text in texts:
            try:
                embedding = self.embed(text)
                embeddings.append(embedding)
            except HTTPException:
                # On error, return zero vector
                embeddings.append([0.0] * 384)
        
        return embeddings
    
    @property
    def dimension(self) -> int:
        """Embedding dimension for this model"""
        return 384
    
    @property
    def model_name(self) -> str:
        """Model name"""
        return self.MODEL_NAME

