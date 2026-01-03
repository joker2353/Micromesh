"""
Qdrant Client Wrapper
Provides vendor-isolated vector storage and retrieval
"""

from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct, Filter, FieldCondition, MatchValue
from typing import List, Dict, Any, Optional
from fastapi import HTTPException, status
import uuid


class QdrantClientWrapper:
    """
    Wrapper for Qdrant client with vendor isolation enforcement
    
    Design principle: Each vendor gets separate collections per modality
    Collection naming: {vendor_id}_text, {vendor_id}_image
    This ensures structural isolation - no code path can cross vendors
    """
    
    def __init__(self, host: str = "localhost", port: int = 6333, path: Optional[str] = None):
        """
        Initialize Qdrant client
        
        Args:
            host: Qdrant server host (ignored if path is provided)
            port: Qdrant server port (ignored if path is provided)
            path: Local storage path for file-based Qdrant (no server needed)
        """
        try:
            if path:
                # Use local file-based storage (no server required)
                import os
                os.makedirs(path, exist_ok=True)
                self.client = QdrantClient(path=path)
                self.mode = "local"
                print(f"[OK] Qdrant initialized in LOCAL mode at: {path}")
            else:
                # Connect to Qdrant server
                self.client = QdrantClient(host=host, port=port)
                self.mode = "server"
                # Test connection
                self.client.get_collections()
                print(f"[OK] Qdrant connected to server at: {host}:{port}")
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail=(
                    f"Failed to initialize Qdrant. "
                    f"Mode: {'local' if path else 'server'}. "
                    f"Error: {str(e)}"
                )
            )
    
    def _get_collection_name(self, vendor_id: str, modality: str) -> str:
        """
        Generate vendor-isolated collection name
        
        Args:
            vendor_id: Unique vendor identifier
            modality: Data modality ('text' or 'image')
            
        Returns:
            Collection name with vendor isolation
        """
        if not vendor_id or not isinstance(vendor_id, str):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="vendor_id must be a non-empty string"
            )
        
        if modality not in ["text", "image"]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid modality: {modality}. Must be 'text' or 'image'"
            )
        
        # Sanitize vendor_id for collection name
        safe_vendor_id = vendor_id.replace(" ", "_").replace("-", "_").lower()
        return f"{safe_vendor_id}_{modality}"
    
    def collection_exists(self, vendor_id: str, modality: str) -> bool:
        """
        Check if collection exists for vendor and modality
        
        Args:
            vendor_id: Vendor identifier
            modality: Data modality
            
        Returns:
            True if collection exists
        """
        collection_name = self._get_collection_name(vendor_id, modality)
        try:
            collections = self.client.get_collections().collections
            return any(c.name == collection_name for c in collections)
        except Exception:
            return False
    
    def create_collection(
        self,
        vendor_id: str,
        modality: str,
        vector_size: int
    ) -> str:
        """
        Create vendor-isolated collection
        
        Args:
            vendor_id: Unique vendor identifier
            modality: Data modality ('text' or 'image')
            vector_size: Dimension of vectors (384 for text, 512 for image)
            
        Returns:
            Collection name
            
        Raises:
            HTTPException: On validation or creation failure
        """
        collection_name = self._get_collection_name(vendor_id, modality)
        
        # Check if already exists
        if self.collection_exists(vendor_id, modality):
            return collection_name
        
        try:
            # Create collection with cosine distance metric
            self.client.create_collection(
                collection_name=collection_name,
                vectors_config=VectorParams(
                    size=vector_size,
                    distance=Distance.COSINE
                )
            )
            
            return collection_name
            
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to create collection {collection_name}: {str(e)}"
            )
    
    def upsert_vectors(
        self,
        vendor_id: str,
        modality: str,
        points: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Insert or update vectors in vendor-specific collection
        
        Args:
            vendor_id: Vendor identifier
            modality: Data modality
            points: List of points with structure:
                [
                    {
                        "id": "unique_id",
                        "vector": [0.1, 0.2, ...],
                        "payload": {"item_id": "...", "vendor_id": "...", ...}
                    }
                ]
        
        Returns:
            Status dict
            
        Raises:
            HTTPException: If collection doesn't exist or upsert fails
        """
        collection_name = self._get_collection_name(vendor_id, modality)
        
        # Verify collection exists
        if not self.collection_exists(vendor_id, modality):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=(
                    f"Collection {collection_name} does not exist. "
                    f"Create it first by indexing data for vendor {vendor_id}."
                )
            )
        
        try:
            # Convert to PointStruct objects
            qdrant_points = []
            for point in points:
                # Enforce vendor_id in payload (structural isolation)
                payload = point.get("payload", {})
                payload["vendor_id"] = vendor_id
                payload["modality"] = modality
                
                qdrant_points.append(
                    PointStruct(
                        id=point.get("id", str(uuid.uuid4())),
                        vector=point["vector"],
                        payload=payload
                    )
                )
            
            # Upsert to Qdrant
            operation_info = self.client.upsert(
                collection_name=collection_name,
                points=qdrant_points
            )
            
            return {
                "status": "success",
                "collection": collection_name,
                "points_upserted": len(qdrant_points),
                "operation_id": operation_info.operation_id if hasattr(operation_info, 'operation_id') else None
            }
            
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to upsert vectors: {str(e)}"
            )
    
    def search(
        self,
        vendor_id: str,
        modality: str,
        query_vector: List[float],
        top_k: int = 10,
        score_threshold: Optional[float] = None
    ) -> List[Dict[str, Any]]:
        """
        Search vectors in vendor-specific collection
        
        CRITICAL: Only searches within vendor's collection
        Cross-vendor queries are structurally impossible
        
        Args:
            vendor_id: Vendor identifier (MUST match collection owner)
            modality: Data modality
            query_vector: Query vector (must match collection dimension)
            top_k: Number of results to return
            score_threshold: Optional minimum score threshold
            
        Returns:
            List of search results with structure:
                [
                    {
                        "id": "point_id",
                        "score": 0.95,
                        "payload": {"item_id": "...", "vendor_id": "...", ...}
                    }
                ]
            
        Raises:
            HTTPException: If collection doesn't exist or search fails
        """
        collection_name = self._get_collection_name(vendor_id, modality)
        
        # VENDOR ISOLATION CHECK: Collection must exist for this vendor
        if not self.collection_exists(vendor_id, modality):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=(
                    f"No {modality} data found for vendor {vendor_id}. "
                    f"Index some data first using POST /index/{modality}."
                )
            )
        
        try:
            # Search with vendor_id filter as additional safety layer
            # Even though collection is vendor-specific, we double-check
            from qdrant_client.models import QueryRequest, VectorInput
            search_result = self.client.query_points(
                collection_name=collection_name,
                query=query_vector,
                limit=top_k,
                score_threshold=score_threshold,
                query_filter=Filter(
                    must=[
                        FieldCondition(
                            key="vendor_id",
                            match=MatchValue(value=vendor_id)
                        )
                    ]
                )
            ).points
            
            # Convert to dict format
            results = []
            for hit in search_result:
                results.append({
                    "id": str(hit.id),
                    "score": float(hit.score),
                    "payload": hit.payload
                })
            
            return results
            
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Search failed in collection {collection_name}: {str(e)}"
            )
    
    def delete_collection(self, vendor_id: str, modality: str) -> Dict[str, Any]:
        """
        Delete vendor's collection (for cleanup/testing)
        
        Args:
            vendor_id: Vendor identifier
            modality: Data modality
            
        Returns:
            Status dict
        """
        collection_name = self._get_collection_name(vendor_id, modality)
        
        if not self.collection_exists(vendor_id, modality):
            return {
                "status": "not_found",
                "collection": collection_name,
                "message": "Collection does not exist"
            }
        
        try:
            self.client.delete_collection(collection_name)
            return {
                "status": "deleted",
                "collection": collection_name,
                "message": f"Successfully deleted collection {collection_name}"
            }
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to delete collection: {str(e)}"
            )
    
    def get_collection_info(self, vendor_id: str, modality: str) -> Dict[str, Any]:
        """
        Get information about vendor's collection
        
        Args:
            vendor_id: Vendor identifier
            modality: Data modality
            
        Returns:
            Collection info dict
        """
        collection_name = self._get_collection_name(vendor_id, modality)
        
        if not self.collection_exists(vendor_id, modality):
            return {
                "exists": False,
                "collection_name": collection_name,
                "vendor_id": vendor_id,
                "modality": modality
            }
        
        try:
            info = self.client.get_collection(collection_name)
            return {
                "exists": True,
                "collection_name": collection_name,
                "vendor_id": vendor_id,
                "modality": modality,
                "vectors_count": info.vectors_count,
                "points_count": info.points_count,
                "status": info.status
            }
        except Exception as e:
            return {
                "exists": False,
                "error": str(e)
            }

