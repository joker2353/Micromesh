"""
Indexing API endpoints
"""

from fastapi import APIRouter, HTTPException, status
from app.models.schemas import IndexTextRequest, IndexImageRequest
from app.core.isolation import validate_vendor_id
from app.core.retriever import HFUnifiedRetriever
from typing import Dict, Any

router = APIRouter(prefix="/index", tags=["Indexing"])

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
    response_model=Dict[str, Any],
    status_code=status.HTTP_201_CREATED,
    summary="Index text items",
    description="Index text items for a specific vendor with strict isolation"
)
async def index_text(request: IndexTextRequest) -> Dict[str, Any]:
    """
    Index text items for a vendor
    
    - **vendor_id**: Unique vendor identifier (required)
    - **items**: List of items with text content to index
    
    Returns indexing status and count
    """
    # Enforce vendor isolation
    validate_vendor_id(request.vendor_id)
    
    # Perform indexing (mock in Phase 1)
    result = get_retriever().index_text(
        vendor_id=request.vendor_id,
        items=request.items
    )
    
    return result


@router.post(
    "/image",
    response_model=Dict[str, Any],
    status_code=status.HTTP_201_CREATED,
    summary="Index image items",
    description="Index image items for a specific vendor with strict isolation"
)
async def index_image(request: IndexImageRequest) -> Dict[str, Any]:
    """
    Index image items for a vendor
    
    - **vendor_id**: Unique vendor identifier (required)
    - **items**: List of items with image references to index
    
    Returns indexing status and count
    """
    # Enforce vendor isolation
    validate_vendor_id(request.vendor_id)
    
    # Perform indexing (mock in Phase 1)
    result = get_retriever().index_image(
        vendor_id=request.vendor_id,
        items=request.items
    )
    
    return result

