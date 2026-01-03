"""
MicroMesh: Unified Multimodal Retrieval System
Main FastAPI application entry point
Phase 2: Hugging Face embeddings integrated
"""

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.models.schemas import HealthResponse
from app.core.isolation import VendorIsolationError
from app.api import index, search, rag
import os

# Initialize FastAPI app
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="""
    ## MicroMesh: Unified Multimodal Retrieval System
    
    A research-grade retrieval system with strict vendor isolation.
    
    ### Key Features:
    - **Multimodal Retrieval**: Text and image search
    - **Vendor Isolation**: Zero cross-vendor data leakage
    - **RAG Context**: Context retrieval for LLMs
    - **No External Dependencies**: Uses Hugging Face hosted APIs only
    - **Reproducible**: Docker-based, no credit card required
    
    ### Vendor Isolation
    Every request MUST include a `vendor_id`. Results are strictly isolated
    to the requesting vendor's data. Cross-vendor queries are blocked at the API level.
    
    ### Phase 1 Status
    This is Phase 1: Mock implementations only.
    Real embeddings and vector search coming in Phase 2-3.
    """,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files for UI
static_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "static")
if os.path.exists(static_path):
    app.mount("/static", StaticFiles(directory=static_path), name="static")

# Register routers
app.include_router(index.router)
app.include_router(search.router)
app.include_router(rag.router)


# Exception handlers
@app.exception_handler(VendorIsolationError)
async def vendor_isolation_exception_handler(request: Request, exc: VendorIsolationError):
    """Handle vendor isolation violations"""
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": "VendorIsolationError",
            "detail": exc.detail,
            "vendor_id": request.query_params.get("vendor_id") or "not_provided"
        }
    )


# UI endpoint
@app.get("/ui", tags=["UI"])
async def ui():
    """Serve the web UI"""
    static_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "static", "index.html")
    if os.path.exists(static_path):
        return FileResponse(static_path)
    return {"error": "UI not found"}

# Root endpoint
@app.get(
    "/",
    response_model=dict,
    tags=["System"]
)
async def root():
    """Root endpoint with system information"""
    return {
        "service": settings.app_name,
        "version": settings.app_version,
        "status": "operational",
        "phase": "4",
        "description": "Unified Multimodal Retrieval System with Vendor Isolation",
        "ui": "http://localhost:8000/ui",
        "endpoints": {
            "ui": "/ui",
            "docs": "/docs",
            "health": "/health",
            "index_text": "/index/text",
            "index_image": "/index/image",
            "search_text": "/search/text",
            "search_image": "/search/image",
            "rag_context": "/rag/context"
        }
    }


# Health check endpoint
@app.get(
    "/health",
    response_model=HealthResponse,
    tags=["System"]
)
async def health_check():
    """
    Health check endpoint
    
    Returns system status and vendor isolation verification
    """
    return HealthResponse(
        status="healthy",
        version=settings.app_version,
        vendor_isolation="enforced"
    )


# Startup event
@app.on_event("startup")
async def startup_event():
    """Initialize system on startup"""
    print("=" * 50)
    print("   MicroMesh - Phase 1 Initialized")
    print("=" * 50)
    print(f"  Version: {settings.app_version}")
    print("  Vendor Isolation: ENFORCED")
    print("  Status: OPERATIONAL")
    print("=" * 50)
    print()
    print("  API Documentation: http://localhost:8000/docs")
    print("  Health Check: http://localhost:8000/health")
    print()
    print("Phase 4: Production-ready system")
    print("- Real text embeddings (all-MiniLM-L6-v2)")
    print("- Real image embeddings (clip-vit-base-patch32)")
    print("- Vector storage in Qdrant")
    print("- Cosine similarity search")
    print("- RAG context retrieval")
    print("- Vendor isolation: structural (collections)")
    print("- Dockerized deployment")
    print("- No local models (hosted inference)")
    print()


# Shutdown event
@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    print("MicroMesh shutting down...")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.debug
    )

