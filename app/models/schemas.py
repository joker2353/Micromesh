"""
Pydantic schemas for request/response validation
"""

from pydantic import BaseModel, Field, validator
from typing import List, Optional, Dict, Any


class IndexTextRequest(BaseModel):
    """Request schema for text indexing"""
    vendor_id: str = Field(..., min_length=1, max_length=64, description="Unique vendor identifier")
    items: List[Dict[str, Any]] = Field(..., min_items=1, description="List of items to index")
    
    class Config:
        json_schema_extra = {
            "example": {
                "vendor_id": "vendor_001",
                "items": [
                    {
                        "product_id": "prod_123",
                        "text": "Wireless Bluetooth Headphones",
                        "description": "High-quality audio with noise cancellation"
                    }
                ]
            }
        }


class IndexImageRequest(BaseModel):
    """Request schema for image indexing"""
    vendor_id: str = Field(..., min_length=1, max_length=64, description="Unique vendor identifier")
    items: List[Dict[str, Any]] = Field(..., min_items=1, description="List of image items to index")
    
    class Config:
        json_schema_extra = {
            "example": {
                "vendor_id": "vendor_001",
                "items": [
                    {
                        "product_id": "prod_123",
                        "image_url": "https://example.com/product.jpg"
                    }
                ]
            }
        }


class SearchTextRequest(BaseModel):
    """Request schema for text search"""
    vendor_id: str = Field(..., min_length=1, max_length=64, description="Unique vendor identifier")
    query: str = Field(..., min_length=1, description="Search query text")
    top_k: int = Field(default=10, ge=1, le=100, description="Number of results to return")
    
    class Config:
        json_schema_extra = {
            "example": {
                "vendor_id": "vendor_001",
                "query": "wireless headphones",
                "top_k": 5
            }
        }


class SearchImageRequest(BaseModel):
    """Request schema for image search"""
    vendor_id: str = Field(..., min_length=1, max_length=64, description="Unique vendor identifier")
    image_ref: str = Field(..., min_length=1, description="Image reference (URL or base64)")
    top_k: int = Field(default=10, ge=1, le=100, description="Number of results to return")
    
    class Config:
        json_schema_extra = {
            "example": {
                "vendor_id": "vendor_001",
                "image_ref": "https://example.com/query_image.jpg",
                "top_k": 5
            }
        }


class RagContextRequest(BaseModel):
    """Request schema for RAG context retrieval"""
    vendor_id: str = Field(..., min_length=1, max_length=64, description="Unique vendor identifier")
    query: str = Field(..., min_length=1, description="Query for context retrieval")
    top_k: int = Field(default=10, ge=1, le=100, description="Number of context items to return")
    
    class Config:
        json_schema_extra = {
            "example": {
                "vendor_id": "vendor_001",
                "query": "What are the best wireless headphones?",
                "top_k": 5
            }
        }


class SearchResult(BaseModel):
    """Individual search result"""
    product_id: str = Field(..., description="Product identifier")
    score: float = Field(..., ge=0.0, le=1.0, description="Relevance score")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata")
    
    class Config:
        json_schema_extra = {
            "example": {
                "product_id": "prod_123",
                "score": 0.95,
                "metadata": {
                    "text": "Wireless Bluetooth Headphones",
                    "vendor_id": "vendor_001"
                }
            }
        }


class SearchResponse(BaseModel):
    """Response schema for search operations"""
    vendor_id: str = Field(..., description="Vendor identifier used in search")
    query: str = Field(..., description="Search query")
    results: List[SearchResult] = Field(default_factory=list, description="Search results")
    total_results: int = Field(..., description="Total number of results")
    
    class Config:
        json_schema_extra = {
            "example": {
                "vendor_id": "vendor_001",
                "query": "wireless headphones",
                "results": [
                    {
                        "product_id": "prod_123",
                        "score": 0.95,
                        "metadata": {"text": "Wireless Bluetooth Headphones"}
                    }
                ],
                "total_results": 1
            }
        }


class RagResponse(BaseModel):
    """Response schema for RAG context retrieval"""
    vendor_id: str = Field(..., description="Vendor identifier")
    query: str = Field(..., description="Original query")
    context_items: List[SearchResult] = Field(default_factory=list, description="Retrieved context")
    formatted_context: str = Field(..., description="Formatted context string for LLM")
    
    class Config:
        json_schema_extra = {
            "example": {
                "vendor_id": "vendor_001",
                "query": "What are the best wireless headphones?",
                "context_items": [
                    {
                        "product_id": "prod_123",
                        "score": 0.95,
                        "metadata": {"text": "Wireless Bluetooth Headphones"}
                    }
                ],
                "formatted_context": "Context 1: Wireless Bluetooth Headphones..."
            }
        }


class HealthResponse(BaseModel):
    """Health check response"""
    status: str = Field(..., description="Service status")
    version: str = Field(..., description="API version")
    vendor_isolation: str = Field(..., description="Vendor isolation status")
    
    class Config:
        json_schema_extra = {
            "example": {
                "status": "healthy",
                "version": "0.1.0",
                "vendor_isolation": "enforced"
            }
        }

