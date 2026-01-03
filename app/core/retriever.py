"""
Unified Retriever Interface
Abstract base class defining the contract for all retrieval operations
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from app.models.schemas import SearchResult
from app.providers.hf_text import HFTextEmbeddingProvider
from app.providers.hf_image import HFImageEmbeddingProvider
from app.db.qdrant import QdrantClientWrapper
from app.config import settings
from fastapi import HTTPException
import uuid
import hashlib


class UnifiedRetriever(ABC):
    """
    Abstract base class for unified multimodal retrieval
    
    This interface supports:
    - Text indexing and search
    - Image indexing and search
    - RAG context retrieval
    
    All operations enforce vendor isolation at the data layer
    """
    
    @abstractmethod
    def index_text(self, vendor_id: str, items: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Index text items for a vendor
        
        Args:
            vendor_id: Unique vendor identifier
            items: List of items with text content
            
        Returns:
            Dict with indexing status
        """
        pass
    
    @abstractmethod
    def index_image(self, vendor_id: str, items: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Index image items for a vendor
        
        Args:
            vendor_id: Unique vendor identifier
            items: List of items with image references
            
        Returns:
            Dict with indexing status
        """
        pass
    
    @abstractmethod
    def search_text(self, vendor_id: str, query: str, top_k: int) -> List[SearchResult]:
        """
        Search text items for a vendor
        
        Args:
            vendor_id: Unique vendor identifier
            query: Search query text
            top_k: Number of results to return
            
        Returns:
            List of SearchResult objects
        """
        pass
    
    @abstractmethod
    def search_image(self, vendor_id: str, image_ref: str, top_k: int) -> List[SearchResult]:
        """
        Search image items for a vendor
        
        Args:
            vendor_id: Unique vendor identifier
            image_ref: Image reference (URL or base64)
            top_k: Number of results to return
            
        Returns:
            List of SearchResult objects
        """
        pass
    
    @abstractmethod
    def rag_context(self, vendor_id: str, query: str, top_k: int) -> Dict[str, Any]:
        """
        Retrieve context for RAG (Retrieval Augmented Generation)
        
        Args:
            vendor_id: Unique vendor identifier
            query: Query for context retrieval
            top_k: Number of context items
            
        Returns:
            Dict with context items and formatted context string
        """
        pass


class MockRetriever(UnifiedRetriever):
    """
    Mock implementation of UnifiedRetriever
    Returns placeholder data for Phase 1 testing
    
    NO external API calls, NO embeddings, NO real search logic
    """
    
    def __init__(self):
        """Initialize mock retriever with in-memory storage"""
        self._text_storage: Dict[str, List[Dict[str, Any]]] = {}
        self._image_storage: Dict[str, List[Dict[str, Any]]] = {}
    
    def index_text(self, vendor_id: str, items: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Mock text indexing - stores items in memory"""
        if vendor_id not in self._text_storage:
            self._text_storage[vendor_id] = []
        
        self._text_storage[vendor_id].extend(items)
        
        return {
            "status": "success",
            "vendor_id": vendor_id,
            "indexed_count": len(items),
            "total_items": len(self._text_storage[vendor_id]),
            "message": f"Successfully indexed {len(items)} text items for vendor {vendor_id}"
        }
    
    def index_image(self, vendor_id: str, items: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Mock image indexing - stores items in memory"""
        if vendor_id not in self._image_storage:
            self._image_storage[vendor_id] = []
        
        self._image_storage[vendor_id].extend(items)
        
        return {
            "status": "success",
            "vendor_id": vendor_id,
            "indexed_count": len(items),
            "total_items": len(self._image_storage[vendor_id]),
            "message": f"Successfully indexed {len(items)} image items for vendor {vendor_id}"
        }
    
    def search_text(self, vendor_id: str, query: str, top_k: int) -> List[SearchResult]:
        """Mock text search - returns mock results"""
        # Return mock results demonstrating vendor isolation
        vendor_items = self._text_storage.get(vendor_id, [])
        
        # Return up to top_k items from vendor's data
        results = []
        for i, item in enumerate(vendor_items[:top_k]):
            results.append(
                SearchResult(
                    product_id=item.get("product_id", f"mock_prod_{i}"),
                    score=0.95 - (i * 0.05),  # Descending scores
                    metadata={
                        "vendor_id": vendor_id,
                        "text": item.get("text", "Mock product text"),
                        "query": query,
                        "modality": "text"
                    }
                )
            )
        
        # If no real data, return one mock result
        if not results:
            results.append(
                SearchResult(
                    product_id="mock_prod_001",
                    score=0.85,
                    metadata={
                        "vendor_id": vendor_id,
                        "text": f"Mock result for query: {query}",
                        "query": query,
                        "modality": "text",
                        "note": "This is mock data - no real search performed"
                    }
                )
            )
        
        return results
    
    def search_image(self, vendor_id: str, image_ref: str, top_k: int) -> List[SearchResult]:
        """Mock image search - returns mock results"""
        vendor_items = self._image_storage.get(vendor_id, [])
        
        results = []
        for i, item in enumerate(vendor_items[:top_k]):
            results.append(
                SearchResult(
                    product_id=item.get("product_id", f"mock_img_{i}"),
                    score=0.92 - (i * 0.05),
                    metadata={
                        "vendor_id": vendor_id,
                        "image_url": item.get("image_url", "https://example.com/mock.jpg"),
                        "image_ref": image_ref,
                        "modality": "image"
                    }
                )
            )
        
        if not results:
            results.append(
                SearchResult(
                    product_id="mock_img_001",
                    score=0.88,
                    metadata={
                        "vendor_id": vendor_id,
                        "image_url": "https://example.com/mock_result.jpg",
                        "image_ref": image_ref,
                        "modality": "image",
                        "note": "This is mock data - no real image search performed"
                    }
                )
            )
        
        return results
    
    def rag_context(self, vendor_id: str, query: str, top_k: int) -> Dict[str, Any]:
        """Mock RAG context retrieval"""
        # Get text search results as context
        context_items = self.search_text(vendor_id, query, top_k)
        
        # Format context for LLM (mock format)
        formatted_parts = []
        for i, item in enumerate(context_items, 1):
            text = item.metadata.get("text", "No text available")
            formatted_parts.append(f"Context {i}: {text}")
        
        formatted_context = "\n\n".join(formatted_parts)
        
        return {
            "vendor_id": vendor_id,
            "query": query,
            "context_items": context_items,
            "formatted_context": formatted_context,
            "note": "This is mock RAG context - no LLM called"
        }


class HFUnifiedRetriever(UnifiedRetriever):
    """
    Hugging Face + Qdrant retriever with real embeddings and vector search
    Phase 3: Uses HF Inference API for embeddings + Qdrant for storage/retrieval
    
    Vendor isolation enforced by:
    1. Separate Qdrant collections per vendor
    2. Collection naming: {vendor_id}_{modality}
    3. Payload-level vendor_id verification
    """
    
    # Class-level singleton for Qdrant client (shared across all instances)
    _shared_qdrant = None
    
    def __init__(self, qdrant_host: str = None, qdrant_port: int = None, qdrant_path: str = None):
        """
        Initialize HF retriever with embedding providers and Qdrant
        
        Args:
            qdrant_host: Qdrant server host (defaults to settings)
            qdrant_port: Qdrant server port (defaults to settings)
            qdrant_path: Local storage path (defaults to settings, if set uses local mode)
        """
        # Initialize embedding providers
        self.text_provider = HFTextEmbeddingProvider()
        self.image_provider = HFImageEmbeddingProvider()
        
        # Use shared Qdrant client singleton to avoid multiple instances
        if HFUnifiedRetriever._shared_qdrant is None:
            path = qdrant_path or settings.qdrant_path
            if path:
                # Use local file-based storage
                HFUnifiedRetriever._shared_qdrant = QdrantClientWrapper(path=path)
            else:
                # Connect to Qdrant server
                host = qdrant_host or settings.qdrant_host
                port = qdrant_port or settings.qdrant_port
                HFUnifiedRetriever._shared_qdrant = QdrantClientWrapper(host=host, port=port)
        
        self.qdrant = HFUnifiedRetriever._shared_qdrant
    
    def index_text(self, vendor_id: str, items: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Index text items with real embeddings in Qdrant
        
        Args:
            vendor_id: Unique vendor identifier
            items: List of items with text content
            
        Returns:
            Dict with indexing status
        """
        # Ensure collection exists
        if not self.qdrant.collection_exists(vendor_id, "text"):
            self.qdrant.create_collection(
                vendor_id=vendor_id,
                modality="text",
                vector_size=self.text_provider.dimension
            )
        
        # Generate embeddings and prepare points for Qdrant
        points = []
        embeddings_generated = 0
        
        for item in items:
            text = item.get("text", item.get("description", ""))
            item_id = item.get("product_id", item.get("item_id", f"item_{len(points)}"))
            
            if text:
                try:
                    # Generate real embedding using HF API
                    embedding = self.text_provider.embed(text)
                    
                    # Prepare point for Qdrant
                    # Generate deterministic UUID from vendor_id and item_id
                    point_uuid = str(uuid.uuid5(uuid.NAMESPACE_DNS, f"{vendor_id}_{item_id}"))
                    
                    points.append({
                        "id": point_uuid,
                        "vector": embedding,
                        "payload": {
                            "vendor_id": vendor_id,
                            "item_id": item_id,
                            "modality": "text",
                            "text": text,
                            "qdrant_id": point_uuid,
                            **{k: v for k, v in item.items() if k not in ["text", "product_id", "item_id"]}
                        }
                    })
                    embeddings_generated += 1
                    
                except Exception as e:
                    print(f"Warning: Failed to generate embedding for item {item_id}: {e}")
                    continue
        
        # Upsert to Qdrant
        if points:
            upsert_result = self.qdrant.upsert_vectors(
                vendor_id=vendor_id,
                modality="text",
                points=points
            )
        
        collection_info = self.qdrant.get_collection_info(vendor_id, "text")
        
        return {
            "status": "success",
            "vendor_id": vendor_id,
            "indexed_count": len(items),
            "embeddings_generated": embeddings_generated,
            "vectors_stored": len(points),
            "total_items": collection_info.get("points_count", len(points)),
            "message": f"Successfully indexed {len(items)} text items for vendor {vendor_id}",
            "embedding_dimension": self.text_provider.dimension,
            "model": self.text_provider.model_name,
            "collection": self.qdrant._get_collection_name(vendor_id, "text")
        }
    
    def index_image(self, vendor_id: str, items: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Index image items with real embeddings in Qdrant
        
        Args:
            vendor_id: Unique vendor identifier
            items: List of items with image references
            
        Returns:
            Dict with indexing status
        """
        # Ensure collection exists
        if not self.qdrant.collection_exists(vendor_id, "image"):
            self.qdrant.create_collection(
                vendor_id=vendor_id,
                modality="image",
                vector_size=self.image_provider.dimension
            )
        
        # Generate embeddings and prepare points
        points = []
        embeddings_generated = 0
        
        for item in items:
            image_ref = item.get("image_url", item.get("image_ref", ""))
            item_id = item.get("product_id", item.get("item_id", f"img_{len(points)}"))
            
            if image_ref:
                try:
                    # Generate real embedding using HF API
                    embedding = self.image_provider.embed(image_ref)
                    
                    # Prepare point for Qdrant
                    # Generate deterministic UUID from vendor_id and item_id
                    point_uuid = str(uuid.uuid5(uuid.NAMESPACE_DNS, f"{vendor_id}_{item_id}_image"))
                    
                    points.append({
                        "id": point_uuid,
                        "vector": embedding,
                        "payload": {
                            "vendor_id": vendor_id,
                            "item_id": item_id,
                            "modality": "image",
                            "image_url": image_ref,
                            "qdrant_id": point_uuid,
                            **{k: v for k, v in item.items() if k not in ["image_url", "image_ref", "product_id", "item_id"]}
                        }
                    })
                    embeddings_generated += 1
                    
                except Exception as e:
                    print(f"Warning: Failed to generate embedding for image {item_id}: {e}")
                    continue
        
        # Upsert to Qdrant
        if points:
            upsert_result = self.qdrant.upsert_vectors(
                vendor_id=vendor_id,
                modality="image",
                points=points
            )
        
        collection_info = self.qdrant.get_collection_info(vendor_id, "image")
        
        return {
            "status": "success",
            "vendor_id": vendor_id,
            "indexed_count": len(items),
            "embeddings_generated": embeddings_generated,
            "vectors_stored": len(points),
            "total_items": collection_info.get("points_count", len(points)),
            "message": f"Successfully indexed {len(items)} image items for vendor {vendor_id}",
            "embedding_dimension": self.image_provider.dimension,
            "model": self.image_provider.model_name,
            "collection": self.qdrant._get_collection_name(vendor_id, "image")
        }
    
    def search_text(self, vendor_id: str, query: str, top_k: int) -> List[SearchResult]:
        """
        Search text items using real vector similarity in Qdrant
        Phase 3: Real cosine similarity search with vendor isolation
        
        Args:
            vendor_id: Unique vendor identifier
            query: Search query text
            top_k: Number of results to return
            
        Returns:
            List of SearchResult objects (only from vendor's collection)
        """
        # Generate query embedding
        try:
            query_embedding = self.text_provider.embed(query)
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to generate query embedding: {str(e)}"
            )
        
        # Search in vendor-specific collection
        try:
            search_results = self.qdrant.search(
                vendor_id=vendor_id,
                modality="text",
                query_vector=query_embedding,
                top_k=top_k
            )
        except HTTPException:
            # Collection doesn't exist - no data indexed yet
            raise
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Search failed: {str(e)}"
            )
        
        # Convert to SearchResult objects
        results = []
        for hit in search_results:
            payload = hit.get("payload", {})
            
            # VENDOR ISOLATION VERIFICATION
            # This should never fail due to structural isolation, but we check anyway
            if payload.get("vendor_id") != vendor_id:
                print(f"CRITICAL: Vendor leakage detected! Expected {vendor_id}, got {payload.get('vendor_id')}")
                continue  # Skip leaked result
            
            results.append(
                SearchResult(
                    product_id=payload.get("item_id", hit.get("id")),
                    score=hit.get("score", 0.0),
                    metadata={
                        "vendor_id": payload.get("vendor_id"),
                        "text": payload.get("text", ""),
                        "query": query,
                        "modality": "text",
                        "qdrant_id": hit.get("id"),
                        **{k: v for k, v in payload.items() if k not in ["vendor_id", "item_id", "modality", "text"]}
                    }
                )
            )
        
        return results
    
    def search_image(self, vendor_id: str, image_ref: str, top_k: int) -> List[SearchResult]:
        """
        Search image items using real vector similarity in Qdrant
        Phase 3: Real cosine similarity search with vendor isolation
        
        Args:
            vendor_id: Unique vendor identifier
            image_ref: Image reference (URL or base64)
            top_k: Number of results to return
            
        Returns:
            List of SearchResult objects (only from vendor's collection)
        """
        # Generate query embedding
        try:
            query_embedding = self.image_provider.embed(image_ref)
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to generate image query embedding: {str(e)}"
            )
        
        # Search in vendor-specific collection
        try:
            search_results = self.qdrant.search(
                vendor_id=vendor_id,
                modality="image",
                query_vector=query_embedding,
                top_k=top_k
            )
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Image search failed: {str(e)}"
            )
        
        # Convert to SearchResult objects
        results = []
        for hit in search_results:
            payload = hit.get("payload", {})
            
            # VENDOR ISOLATION VERIFICATION
            if payload.get("vendor_id") != vendor_id:
                print(f"CRITICAL: Vendor leakage detected in image search!")
                continue
            
            results.append(
                SearchResult(
                    product_id=payload.get("item_id", hit.get("id")),
                    score=hit.get("score", 0.0),
                    metadata={
                        "vendor_id": payload.get("vendor_id"),
                        "image_url": payload.get("image_url", ""),
                        "image_ref": image_ref,
                        "modality": "image",
                        "qdrant_id": hit.get("id"),
                        **{k: v for k, v in payload.items() if k not in ["vendor_id", "item_id", "modality", "image_url"]}
                    }
                )
            )
        
        return results
    
    def rag_context(self, vendor_id: str, query: str, top_k: int) -> Dict[str, Any]:
        """
        Retrieve RAG context using real embeddings
        
        Args:
            vendor_id: Unique vendor identifier
            query: Query for context retrieval
            top_k: Number of context items
            
        Returns:
            Dict with context items and formatted context
        """
        # Get search results (with real query embedding)
        context_items = self.search_text(vendor_id, query, top_k)
        
        # Format context for LLM
        formatted_parts = []
        for i, item in enumerate(context_items, 1):
            text = item.metadata.get("text", "No text available")
            formatted_parts.append(f"Context {i}: {text}")
        
        formatted_context = "\n\n".join(formatted_parts)
        
        return {
            "vendor_id": vendor_id,
            "query": query,
            "context_items": context_items,
            "formatted_context": formatted_context,
            "embedding_model": self.text_provider.model_name,
            "note": "Phase 2: Real embeddings used for context retrieval"
        }

