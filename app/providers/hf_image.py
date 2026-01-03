"""
Hugging Face Image Embedding Provider
Uses hosted inference API (no local models)
"""

from huggingface_hub import InferenceClient
import requests
import numpy as np
import base64
from typing import List, Optional
from fastapi import HTTPException, status
from app.config import settings


class HFImageEmbeddingProvider:
    """
    Image embedding provider using Hugging Face Inference API
    
    Model: openai/clip-vit-base-patch32
    - Dimension: 512
    - Normalized: L2 norm
    - Hosted: No local computation
    """
    
    MODEL_NAME = "openai/clip-vit-base-patch32"
    TIMEOUT = 10  # seconds
    
    def __init__(self, api_token: Optional[str] = None):
        """
        Initialize image embedding provider
        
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
            return vector
        
        normalized = vec_array / norm
        return normalized.tolist()
    
    def _is_url(self, image_ref: str) -> bool:
        """Check if image_ref is a URL"""
        return image_ref.startswith(('http://', 'https://'))
    
    def _is_base64(self, image_ref: str) -> bool:
        """Check if image_ref is base64 encoded"""
        return image_ref.startswith('data:image/') or (
            len(image_ref) > 100 and '/' not in image_ref and 'http' not in image_ref
        )
    
    def _fetch_image_from_url(self, url: str) -> bytes:
        """
        Fetch image from URL
        
        Args:
            url: Image URL
            
        Returns:
            Image bytes
            
        Raises:
            HTTPException: On fetch failure
        """
        try:
            response = requests.get(url, timeout=self.TIMEOUT)
            
            if response.status_code != 200:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Failed to fetch image from URL: HTTP {response.status_code}"
                )
            
            # Verify it's an image
            content_type = response.headers.get('content-type', '')
            if not content_type.startswith('image/'):
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"URL does not point to an image (content-type: {content_type})"
                )
            
            return response.content
            
        except requests.exceptions.RequestException as e:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Failed to fetch image from URL: {str(e)}"
            )
    
    def _decode_base64_image(self, base64_str: str) -> bytes:
        """
        Decode base64 image
        
        Args:
            base64_str: Base64 encoded image (with or without data URI prefix)
            
        Returns:
            Image bytes
            
        Raises:
            HTTPException: On decode failure
        """
        try:
            # Remove data URI prefix if present
            if base64_str.startswith('data:image/'):
                base64_str = base64_str.split(',', 1)[1]
            
            image_bytes = base64.b64decode(base64_str)
            return image_bytes
            
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Failed to decode base64 image: {str(e)}"
            )
    
    def _call_api(self, image_bytes: bytes) -> List[float]:
        """
        Call Hugging Face Inference API for image embeddings
        
        Args:
            image_bytes: Image data
            
        Returns:
            Raw embedding vector
            
        Raises:
            HTTPException: On API failure
        """
        try:
            # Use feature extraction with image bytes
            embedding = self.client.feature_extraction(
                image_bytes,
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
                        "Please wait a moment and try again."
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
                    detail="Invalid Hugging Face API token."
                )
            
            # Generic error
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail=f"Hugging Face API error: {str(e)}"
            )
    
    def embed(self, image_ref: str) -> List[float]:
        """
        Generate normalized embedding for image
        
        Args:
            image_ref: Image URL or base64 encoded image
            
        Returns:
            Normalized embedding vector (512 dimensions)
            
        Raises:
            HTTPException: On validation or API failure
        """
        # Validate input
        if not image_ref or not image_ref.strip():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Image reference cannot be empty"
            )
        
        image_ref = image_ref.strip()
        
        # Get image bytes
        if self._is_url(image_ref):
            image_bytes = self._fetch_image_from_url(image_ref)
        elif self._is_base64(image_ref):
            image_bytes = self._decode_base64_image(image_ref)
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=(
                    "Invalid image reference. "
                    "Must be a URL (http:// or https://) or base64 encoded image."
                )
            )
        
        # Validate image size (max 5MB for HF API)
        max_size = 5 * 1024 * 1024  # 5MB
        if len(image_bytes) > max_size:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Image too large. Maximum size is 5MB, got {len(image_bytes)} bytes"
            )
        
        # Get embedding from API
        raw_embedding = self._call_api(image_bytes)
        
        # Normalize
        normalized_embedding = self._normalize_vector(raw_embedding)
        
        return normalized_embedding
    
    def embed_batch(self, image_refs: List[str]) -> List[List[float]]:
        """
        Generate embeddings for multiple images
        
        Args:
            image_refs: List of image URLs or base64 strings
            
        Returns:
            List of normalized embedding vectors
            
        Note: Processes sequentially to avoid rate limits
        """
        if not image_refs:
            return []
        
        embeddings = []
        for image_ref in image_refs:
            try:
                embedding = self.embed(image_ref)
                embeddings.append(embedding)
            except HTTPException:
                # On error, return zero vector
                embeddings.append([0.0] * 512)
        
        return embeddings
    
    @property
    def dimension(self) -> int:
        """Embedding dimension for this model"""
        return 512
    
    @property
    def model_name(self) -> str:
        """Model name"""
        return self.MODEL_NAME

