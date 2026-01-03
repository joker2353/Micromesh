# MicroMesh Architecture - Phase 1

## System Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                         CLIENT / USER                            │
│                    (curl, Postman, Browser)                      │
└──────────────────────────┬──────────────────────────────────────┘
                           │ HTTP/JSON
                           ▼
┌─────────────────────────────────────────────────────────────────┐
│                      FASTAPI APPLICATION                         │
│                         (app/main.py)                            │
│                                                                   │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │    Routers   │  │  Middleware  │  │   Exception   │          │
│  │              │  │    (CORS)    │  │   Handlers    │          │
│  └──────────────┘  └──────────────┘  └──────────────┘          │
└──────────────────────────┬──────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────────┐
│                       API LAYER (app/api/)                       │
│                                                                   │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │  index.py    │  │  search.py   │  │   rag.py     │          │
│  │              │  │              │  │              │          │
│  │ POST /index/ │  │ POST /search/│  │ POST /rag/   │          │
│  │   text       │  │   text       │  │   context    │          │
│  │   image      │  │   image      │  │              │          │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘          │
│         │                  │                  │                  │
│         └──────────────────┼──────────────────┘                  │
│                            │                                     │
│                  ┌─────────▼──────────┐                          │
│                  │  validate_vendor_id │                         │
│                  │   (isolation.py)    │                         │
│                  └─────────┬──────────┘                          │
└────────────────────────────┼──────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                    CORE LAYER (app/core/)                        │
│                                                                   │
│  ┌────────────────────────────────────────────────────┐          │
│  │          UnifiedRetriever (Abstract Base)          │          │
│  │                                                     │          │
│  │  - index_text(vendor_id, items)                    │          │
│  │  - index_image(vendor_id, items)                   │          │
│  │  - search_text(vendor_id, query, top_k)            │          │
│  │  - search_image(vendor_id, image_ref, top_k)       │          │
│  │  - rag_context(vendor_id, query, top_k)            │          │
│  └──────────────────────┬─────────────────────────────┘          │
│                         │                                        │
│                         │ implements                             │
│                         ▼                                        │
│  ┌────────────────────────────────────────────────────┐          │
│  │          MockRetriever (Phase 1)                   │          │
│  │                                                     │          │
│  │  Storage:                                          │          │
│  │  - _text_storage: Dict[vendor_id, List[items]]    │          │
│  │  - _image_storage: Dict[vendor_id, List[items]]   │          │
│  │                                                     │          │
│  │  Returns: Mock data with vendor isolation          │          │
│  └────────────────────────────────────────────────────┘          │
│                                                                   │
│  ┌────────────────────────────────────────────────────┐          │
│  │          Vendor Isolation (isolation.py)           │          │
│  │                                                     │          │
│  │  - validate_vendor_id(vendor_id)                   │          │
│  │  - get_vendor_collection_name(vendor_id, modality) │          │
│  │  - enforce_vendor_scope(vendor_id, data_vendor_id) │          │
│  │                                                     │          │
│  │  Raises: VendorIsolationError (HTTP 403)           │          │
│  └────────────────────────────────────────────────────┘          │
│                                                                   │
│  ┌────────────────────────────────────────────────────┐          │
│  │          Policy Manager (policies.py)              │          │
│  │                                                     │          │
│  │  - VendorPolicy (quotas, access levels)            │          │
│  │  - PolicyManager (validation)                      │          │
│  │                                                     │          │
│  │  Status: Placeholder for Phase 4+                  │          │
│  └────────────────────────────────────────────────────┘          │
└─────────────────────────────────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                   MODELS LAYER (app/models/)                     │
│                                                                   │
│  ┌────────────────────────────────────────────────────┐          │
│  │          Pydantic Schemas (schemas.py)             │          │
│  │                                                     │          │
│  │  Request Models:                                   │          │
│  │  - IndexTextRequest                                │          │
│  │  - IndexImageRequest                               │          │
│  │  - SearchTextRequest                               │          │
│  │  - SearchImageRequest                              │          │
│  │  - RagContextRequest                               │          │
│  │                                                     │          │
│  │  Response Models:                                  │          │
│  │  - SearchResponse                                  │          │
│  │  - RagResponse                                     │          │
│  │  - SearchResult                                    │          │
│  │  - HealthResponse                                  │          │
│  │                                                     │          │
│  │  Validation: Types, ranges, required fields        │          │
│  └────────────────────────────────────────────────────┘          │
└─────────────────────────────────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                 CONFIGURATION (app/config.py)                    │
│                                                                   │
│  Settings (Pydantic BaseSettings):                               │
│  - Application config                                            │
│  - HF API credentials (Phase 2+)                                 │
│  - Qdrant config (Phase 3+)                                      │
│  - Firebase config (Phase 4+, optional)                          │
│  - Vendor isolation rules                                        │
│  - Search parameters                                             │
└─────────────────────────────────────────────────────────────────┘
```

---

## Request Flow - Text Search Example

```
1. CLIENT
   │
   │ POST /search/text
   │ {
   │   "vendor_id": "vendor_001",
   │   "query": "wireless headphones",
   │   "top_k": 5
   │ }
   ▼

2. FASTAPI ROUTER (app/api/search.py)
   │
   │ - Receives SearchTextRequest
   │ - Pydantic validates schema
   ▼

3. VENDOR ISOLATION CHECK (app/core/isolation.py)
   │
   │ validate_vendor_id("vendor_001")
   │ - Check non-empty
   │ - Check length limits
   │ - Check for dangerous characters
   │ - Raise VendorIsolationError if invalid
   ▼

4. MOCK RETRIEVER (app/core/retriever.py)
   │
   │ search_text(vendor_id="vendor_001", query="wireless headphones", top_k=5)
   │
   │ Phase 1: Returns mock data from _text_storage["vendor_001"]
   │ Phase 2+: Will call embedding providers + vector DB
   ▼

5. RESPONSE CONSTRUCTION
   │
   │ SearchResponse(
   │   vendor_id="vendor_001",
   │   query="wireless headphones",
   │   results=[SearchResult(...), ...],
   │   total_results=5
   │ )
   ▼

6. CLIENT
   │
   │ Receives JSON response with search results
   │ All results guaranteed to be from vendor_001 only
```

---

## Vendor Isolation Architecture

### Three-Layer Isolation

```
┌─────────────────────────────────────────────────────────────┐
│                    LAYER 1: API LEVEL                        │
│                                                               │
│  Every endpoint calls validate_vendor_id()                   │
│  - Rejects missing vendor_id (422)                           │
│  - Rejects invalid vendor_id (403)                           │
│  - Logs all vendor access                                    │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                   LAYER 2: LOGIC LEVEL                       │
│                                                               │
│  All retriever methods require vendor_id as first parameter  │
│  - Structurally impossible to query without vendor_id        │
│  - Type checking enforces this at development time           │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                   LAYER 3: DATA LEVEL                        │
│                                                               │
│  Phase 1: Separate dict keys per vendor                      │
│  Phase 3+: Separate Qdrant collections per vendor           │
│  - vendor_001_text, vendor_001_image                         │
│  - vendor_002_text, vendor_002_image                         │
│  - Physical isolation at storage layer                       │
└─────────────────────────────────────────────────────────────┘
```

### Isolation Guarantees

1. **API Guarantee**: No request processed without valid vendor_id
2. **Logic Guarantee**: All functions require vendor_id parameter
3. **Data Guarantee**: Separate storage namespaces per vendor
4. **Query Guarantee**: Cross-vendor queries structurally impossible

---

## Phase Progression

### Phase 1 (Current) - Skeleton

```
┌──────────────┐
│   FastAPI    │
│  Mock Data   │
│   In-Memory  │
└──────────────┘
```

**Status**: COMPLETE
- All endpoints operational
- Vendor isolation enforced
- No external dependencies

### Phase 2 (Next) - Embeddings

```
┌──────────────┐      ┌──────────────────┐
│   FastAPI    │ ───► │ Hugging Face API │
│              │      │  (Hosted Models) │
│  Mock Data   │      │                  │
│   In-Memory  │      │ - Text: MiniLM   │
└──────────────┘      │ - Image: CLIP    │
                      └──────────────────┘
```

**Goals**:
- Real embeddings via HF Inference API
- Embedding caching
- Batch processing
- Error handling

### Phase 3 (Future) - Vector DB

```
┌──────────────┐      ┌──────────────────┐      ┌──────────────┐
│   FastAPI    │ ───► │ Hugging Face API │      │   Qdrant     │
│              │      │  (Hosted Models) │      │   Vector DB  │
│  Retriever   │      │                  │      │              │
│   Interface  │      │ - Text: MiniLM   │ ───► │ Vendor-Specific │
└──────────────┘      │ - Image: CLIP    │      │  Collections │
                      └──────────────────┘      └──────────────┘
```

**Goals**:
- Qdrant integration
- Vendor-specific collections
- Real vector search
- Leakage prevention tests

### Phase 4 (Future) - Production

```
┌──────────────┐      ┌──────────────────┐      ┌──────────────┐
│   Docker     │      │                  │      │              │
│   Container  │      │                  │      │              │
│              │      │                  │      │              │
│  ┌────────┐  │      │  Hugging Face    │      │   Qdrant     │
│  │FastAPI │  │ ───► │   Inference API  │ ───► │   Container  │
│  └────────┘  │      │                  │      │              │
│              │      │                  │      │              │
│  (Optional:  │      └──────────────────┘      └──────────────┘
│   Firebase   │
│   Metadata)  │
└──────────────┘
```

**Goals**:
- Docker Compose setup
- One-command deployment
- Complete documentation
- Reproducibility verification

---

## Design Principles

### 1. Vendor Isolation First

Every design decision prioritizes vendor isolation:
- vendor_id is always first parameter
- No shared collections/storage
- Explicit validation at every layer

### 2. Interface-Driven Development

Abstract base classes define contracts:
- UnifiedRetriever interface
- Easy to swap implementations
- Testable in isolation

### 3. No External Dependencies (Phase 1)

Phase 1 must work without:
- API keys
- Internet connection
- Docker
- Database

This ensures:
- Easy development
- Fast testing
- Clear interfaces

### 4. Pydantic-First Validation

All data validated at API boundary:
- Type safety
- Clear error messages
- Automatic documentation

### 5. Fail-Fast Error Handling

Invalid requests rejected immediately:
- Missing vendor_id → 422
- Invalid vendor_id → 403
- Bad data format → 422

---

## Security Considerations

### Vendor Isolation Security

1. **No vendor_id guessing**: Validation prevents common attacks
2. **No SQL injection**: All vendor_ids validated for dangerous chars
3. **No path traversal**: `../` and similar patterns blocked
4. **Explicit logging**: All vendor access logged (future: audit trail)

### Phase 1 Security Status

- ✅ Input validation
- ✅ Type safety
- ✅ Vendor isolation
- ❌ Authentication (not required for research prototype)
- ❌ Rate limiting (Phase 2+)
- ❌ API key management (Phase 2+)

---

## Performance Considerations

### Phase 1 (Mock)

- **Latency**: ~5-10ms (in-memory)
- **Throughput**: Limited by FastAPI async handling
- **Storage**: RAM only, resets on restart

### Phase 2 (HF API)

- **Expected Latency**: 200-500ms per embedding request
- **Bottleneck**: Network calls to HF API
- **Mitigation**: Caching + batch processing

### Phase 3 (Qdrant)

- **Expected Latency**: 10-50ms per vector search
- **Bottleneck**: Vector similarity computation
- **Mitigation**: Optimized Qdrant indexing

---

## Testing Strategy

### Phase 1 Tests

1. **Health Check**: Service operational
2. **Schema Validation**: Pydantic catches bad requests
3. **Vendor Isolation**: Missing vendor_id rejected
4. **CRUD Operations**: Index, search work
5. **Cross-Vendor**: No data leakage between vendors

### Future Tests (Phase 2+)

- Embedding consistency
- HF API error handling
- Vector search accuracy
- Rate limit handling
- Docker deployment

---

## Extension Points

### Adding New Modalities

1. Extend `UnifiedRetriever` with new methods
2. Implement in retriever class
3. Add API endpoints
4. Add Pydantic schemas

Example: Audio search
```python
class UnifiedRetriever(ABC):
    @abstractmethod
    def index_audio(self, vendor_id: str, items: List[Dict]) -> Dict:
        pass
    
    @abstractmethod
    def search_audio(self, vendor_id: str, audio_ref: str, top_k: int) -> List[SearchResult]:
        pass
```

### Adding New Providers

Implement `UnifiedRetriever` interface:
```python
class CustomRetriever(UnifiedRetriever):
    def index_text(self, vendor_id: str, items: List[Dict]) -> Dict:
        # Custom implementation
        pass
```

---

## Summary

**Phase 1 Architecture** provides:

✅ Clean separation of concerns  
✅ Vendor isolation at every layer  
✅ Extensible interface design  
✅ Type-safe request/response handling  
✅ No external dependencies  
✅ Ready for Phase 2 integration  

**Next**: Phase 2 will add real embeddings while preserving all architectural guarantees.


