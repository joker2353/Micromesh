"""
Search API endpoints
"""

from fastapi import APIRouter, HTTPException, status
from app.models.schemas import (
    SearchTextRequest,
    SearchImageRequest,
    SearchResponse
)
from app.core.isolation import validate_vendor_id
from app.core.retriever import HFUnifiedRetriever

router = APIRouter(prefix="/search", tags=["Search"])

# Lazy initialization to avoid multiple instances with uvicorn --reload
_retriever = None

def get_retriever():
    """Get or create retriever instance (lazy initialization)"""
    global _retriever
    if _retriever is None:
        _retriever = HFUnifiedRetriever()
    return _retriever


@router.post(
    "/text",
    response_model=SearchResponse,
    status_code=status.HTTP_200_OK,
    summary="Search text items",
    description="Search text items within a vendor's isolated data"
)
async def search_text(request: SearchTextRequest) -> SearchResponse:
    """
    Search text items for a vendor
    
    - **vendor_id**: Unique vendor identifier (required)
    - **query**: Search query text
    - **top_k**: Number of results to return (default: 10)
    
    Returns search results with relevance scores
    Only returns results from the specified vendor's data
    """
    # Enforce vendor isolation
    validate_vendor_id(request.vendor_id)
    
    # Perform search (mock in Phase 1)
    results = get_retriever().search_text(
        vendor_id=request.vendor_id,
        query=request.query,
        top_k=request.top_k
    )
    
    return SearchResponse(
        vendor_id=request.vendor_id,
        query=request.query,
        results=results,
        total_results=len(results)
    )


@router.post(
    "/image",
    response_model=SearchResponse,
    status_code=status.HTTP_200_OK,
    summary="Search image items",
    description="Search image items within a vendor's isolated data"
)
async def search_image(request: SearchImageRequest) -> SearchResponse:
    """
    Search image items for a vendor
    
    - **vendor_id**: Unique vendor identifier (required)
    - **image_ref**: Image reference (URL or base64)
    - **top_k**: Number of results to return (default: 10)
    
    Returns search results with relevance scores
    Only returns results from the specified vendor's data
    """
    # Enforce vendor isolation
    validate_vendor_id(request.vendor_id)
    
    # Perform search (mock in Phase 1)
    results = get_retriever().search_image(
        vendor_id=request.vendor_id,
        image_ref=request.image_ref,
        top_k=request.top_k
    )
    
    return SearchResponse(
        vendor_id=request.vendor_id,
        query=request.image_ref,
        results=results,
        total_results=len(results)
    )

