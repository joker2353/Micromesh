"""
RAG (Retrieval Augmented Generation) API endpoints
Context retrieval only - NO LLM generation in this system

Phase 4: Optimized RAG context construction
Retrieves vendor-isolated context for downstream LLM usage
"""

from fastapi import APIRouter, HTTPException, status
from app.models.schemas import RagContextRequest, RagResponse
from app.core.isolation import validate_vendor_id
from app.core.retriever import HFUnifiedRetriever

router = APIRouter(prefix="/rag", tags=["RAG Context"])

# Lazy initialization to avoid multiple instances with uvicorn --reload
_retriever = None

def get_retriever():
    """Get or create retriever instance (lazy initialization)"""
    global _retriever
    if _retriever is None:
        _retriever = HFUnifiedRetriever()
    return _retriever


@router.post(
    "/context",
    response_model=RagResponse,
    status_code=status.HTTP_200_OK,
    summary="Retrieve RAG context",
    description="Retrieve vendor-isolated context for retrieval-augmented generation (no LLM generation)"
)
async def get_rag_context(request: RagContextRequest) -> RagResponse:
    """
    Retrieve context for Retrieval-Augmented Generation
    
    This endpoint performs context retrieval ONLY. No text generation occurs.
    
    Process:
    1. Validates vendor_id (enforces isolation)
    2. Embeds query using hosted API
    3. Retrieves top-k similar items from vendor's collection
    4. Formats context for downstream LLM use
    
    **Vendor Isolation**: Only retrieves from vendor's own data
    **No Generation**: Returns structured context, not generated text
    **External LLM**: User provides context to their own LLM
    
    Args:
    - **vendor_id**: Unique vendor identifier (required)
    - **query**: User query for context retrieval
    - **top_k**: Number of context items (default: 10)
    
    Returns:
    - Ranked context items with scores
    - Formatted context string
    - Prompt template suggestion
    
    Note: This system does NOT call LLMs. Context is returned for
    external use in retrieval-augmented generation pipelines.
    """
    # Enforce vendor isolation
    validate_vendor_id(request.vendor_id)
    
    # Retrieve context using real vector search
    try:
        context_data = get_retriever().rag_context(
            vendor_id=request.vendor_id,
            query=request.query,
            top_k=request.top_k
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"RAG context retrieval failed: {str(e)}"
        )
    
    return RagResponse(
        vendor_id=context_data["vendor_id"],
        query=context_data["query"],
        context_items=context_data["context_items"],
        formatted_context=context_data["formatted_context"]
    )

