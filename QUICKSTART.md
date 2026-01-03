# MicroMesh - Phase 1 Quick Start Guide

## Installation & Setup

### 1. Install Dependencies

```bash
pip install fastapi pydantic pydantic-settings uvicorn[standard] python-multipart requests --upgrade
```

### 2. Start the Server

```bash
cd D:\MicroMesh
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

You should see:
```
==================================================
   MicroMesh - Phase 1 Initialized
==================================================
  Version: 0.1.0
  Vendor Isolation: ENFORCED
  Status: OPERATIONAL
==================================================

  API Documentation: http://localhost:8000/docs
  Health Check: http://localhost:8000/health
```

### 3. Run Tests

```bash
python test_phase1_simple.py
```

Expected output:
```
RESULTS: 8/8 tests passed
[SUCCESS] ALL TESTS PASSED!
```

---

## API Examples

### Health Check

```bash
curl http://localhost:8000/health
```

Response:
```json
{
  "status": "healthy",
  "version": "0.1.0",
  "vendor_isolation": "enforced"
}
```

---

### Index Text Data

```bash
curl -X POST http://localhost:8000/index/text ^
  -H "Content-Type: application/json" ^
  -d "{\"vendor_id\": \"vendor_001\", \"items\": [{\"product_id\": \"prod_123\", \"text\": \"Wireless Bluetooth Headphones\", \"description\": \"High-quality audio with noise cancellation\"}]}"
```

Response:
```json
{
  "status": "success",
  "vendor_id": "vendor_001",
  "indexed_count": 1,
  "total_items": 1,
  "message": "Successfully indexed 1 text items for vendor vendor_001"
}
```

---

### Index Image Data

```bash
curl -X POST http://localhost:8000/index/image ^
  -H "Content-Type: application/json" ^
  -d "{\"vendor_id\": \"vendor_001\", \"items\": [{\"product_id\": \"prod_123\", \"image_url\": \"https://example.com/headphones.jpg\"}]}"
```

Response:
```json
{
  "status": "success",
  "vendor_id": "vendor_001",
  "indexed_count": 1,
  "total_items": 1,
  "message": "Successfully indexed 1 image items for vendor vendor_001"
}
```

---

### Search Text

```bash
curl -X POST http://localhost:8000/search/text ^
  -H "Content-Type: application/json" ^
  -d "{\"vendor_id\": \"vendor_001\", \"query\": \"wireless headphones\", \"top_k\": 5}"
```

Response:
```json
{
  "vendor_id": "vendor_001",
  "query": "wireless headphones",
  "results": [
    {
      "product_id": "prod_123",
      "score": 0.95,
      "metadata": {
        "vendor_id": "vendor_001",
        "text": "Wireless Bluetooth Headphones",
        "query": "wireless headphones",
        "modality": "text"
      }
    }
  ],
  "total_results": 1
}
```

---

### Search Images

```bash
curl -X POST http://localhost:8000/search/image ^
  -H "Content-Type: application/json" ^
  -d "{\"vendor_id\": \"vendor_001\", \"image_ref\": \"https://example.com/query.jpg\", \"top_k\": 5}"
```

Response:
```json
{
  "vendor_id": "vendor_001",
  "query": "https://example.com/query.jpg",
  "results": [
    {
      "product_id": "prod_123",
      "score": 0.92,
      "metadata": {
        "vendor_id": "vendor_001",
        "image_url": "https://example.com/headphones.jpg",
        "image_ref": "https://example.com/query.jpg",
        "modality": "image"
      }
    }
  ],
  "total_results": 1
}
```

---

### RAG Context Retrieval

```bash
curl -X POST http://localhost:8000/rag/context ^
  -H "Content-Type: application/json" ^
  -d "{\"vendor_id\": \"vendor_001\", \"query\": \"What are the best wireless headphones?\", \"top_k\": 3}"
```

Response:
```json
{
  "vendor_id": "vendor_001",
  "query": "What are the best wireless headphones?",
  "context_items": [
    {
      "product_id": "prod_123",
      "score": 0.95,
      "metadata": {
        "vendor_id": "vendor_001",
        "text": "Wireless Bluetooth Headphones",
        "query": "What are the best wireless headphones?",
        "modality": "text"
      }
    }
  ],
  "formatted_context": "Context 1: Wireless Bluetooth Headphones\n\nHigh-quality audio with noise cancellation"
}
```

---

## Test Vendor Isolation

### Index Data for Two Vendors

```bash
# Vendor A
curl -X POST http://localhost:8000/index/text ^
  -H "Content-Type: application/json" ^
  -d "{\"vendor_id\": \"vendor_A\", \"items\": [{\"product_id\": \"prod_A1\", \"text\": \"Vendor A Exclusive Product\"}]}"

# Vendor B
curl -X POST http://localhost:8000/index/text ^
  -H "Content-Type: application/json" ^
  -d "{\"vendor_id\": \"vendor_B\", \"items\": [{\"product_id\": \"prod_B1\", \"text\": \"Vendor B Exclusive Product\"}]}"
```

### Search as Vendor A (Should Only See Vendor A's Data)

```bash
curl -X POST http://localhost:8000/search/text ^
  -H "Content-Type: application/json" ^
  -d "{\"vendor_id\": \"vendor_A\", \"query\": \"product\", \"top_k\": 10}"
```

**Expected**: Only returns products with `vendor_id: "vendor_A"` in metadata

### Search as Vendor B (Should Only See Vendor B's Data)

```bash
curl -X POST http://localhost:8000/search/text ^
  -H "Content-Type: application/json" ^
  -d "{\"vendor_id\": \"vendor_B\", \"query\": \"product\", \"top_k\": 10}"
```

**Expected**: Only returns products with `vendor_id: "vendor_B"` in metadata

---

## Missing vendor_id Test

```bash
curl -X POST http://localhost:8000/search/text ^
  -H "Content-Type: application/json" ^
  -d "{\"query\": \"test\", \"top_k\": 5}"
```

**Expected**: HTTP 422 Unprocessable Entity
```json
{
  "detail": [
    {
      "type": "missing",
      "loc": ["body", "vendor_id"],
      "msg": "Field required"
    }
  ]
}
```

---

## Interactive API Documentation

Open in your browser:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

These provide:
- Interactive API testing
- Automatic request/response examples
- Schema documentation
- Try-it-out functionality

---

## What Works in Phase 1

✅ All API endpoints operational  
✅ Vendor isolation enforced  
✅ Mock data returns (no real embeddings yet)  
✅ Request validation via Pydantic  
✅ Health checks  
✅ API documentation  

---

## What's Coming in Phase 2

🔜 Real text embeddings (Hugging Face API)  
🔜 Real image embeddings (CLIP model)  
🔜 Embedding caching  
🔜 Batch processing  
🔜 Error handling & retries  

---

## Troubleshooting

### Server won't start

Make sure you're in the MicroMesh directory:
```bash
cd D:\MicroMesh
```

Check Python version (should be 3.10+):
```bash
python --version
```

### Tests fail

Make sure the server is running in another terminal:
```bash
uvicorn app.main:app --reload
```

### Port already in use

Kill the process using port 8000 or use a different port:
```bash
uvicorn app.main:app --reload --port 8001
```

---

## Need Help?

Check these files:
- `README.md` - Full documentation
- `PHASE1_COMPLETE.md` - Implementation details
- `app/models/schemas.py` - Request/response schemas
- http://localhost:8000/docs - Interactive API docs

---

**Phase 1 Complete** - Ready for Phase 2!


