# Phase 3 Quick Start - Qdrant Vector Database

## 🚀 Prerequisites

### 1. Start Qdrant

```bash
docker run -p 6333:6333 qdrant/qdrant
```

Leave this running in a terminal.

### 2. Start MicroMesh Server

In another terminal:

```powershell
$env:HF_API_TOKEN="YOUR_TOKEN_HERE"
cd D:\MicroMesh
uvicorn app.main:app --reload
```

You should see:
```
Phase 3: Qdrant vector database active
- Vector storage in Qdrant
- Cosine similarity search
- Vendor isolation: structural (collections)
```

---

## 🧪 Quick Test

### Test 1: Index and Search Text

```powershell
# Index some data
curl.exe -X POST http://localhost:8000/index/text `
  -H "Content-Type: application/json" `
  -d '{\"vendor_id\": \"vendor1\", \"items\": [{\"product_id\": \"p1\", \"text\": \"Wireless Bluetooth Headphones with noise cancellation\"}]}'

# Search it
curl.exe -X POST http://localhost:8000/search/text `
  -H "Content-Type: application/json" `
  -d '{\"vendor_id\": \"vendor1\", \"query\": \"wireless audio\", \"top_k\": 5}'
```

**Look for:**
- Real similarity scores (0.0-1.0)
- Actual product returned (not mock data)
- `qdrant_id` in metadata

### Test 2: Vendor Isolation

```powershell
# Index for Vendor A
curl.exe -X POST http://localhost:8000/index/text `
  -H "Content-Type: application/json" `
  -d '{\"vendor_id\": \"vendorA\", \"items\": [{\"product_id\": \"A1\", \"text\": \"Product A\"}]}'

# Index for Vendor B  
curl.exe -X POST http://localhost:8000/index/text `
  -H "Content-Type: application/json" `
  -d '{\"vendor_id\": \"vendorB\", \"items\": [{\"product_id\": \"B1\", \"text\": \"Product B\"}]}'

# Search as Vendor A - should only see A's data
curl.exe -X POST http://localhost:8000/search/text `
  -H "Content-Type: application/json" `
  -d '{\"vendor_id\": \"vendorA\", \"query\": \"Product\", \"top_k\": 10}'
```

---

## 🔒 Run Vendor Isolation Tests (CRITICAL)

```powershell
$env:HF_API_TOKEN="YOUR_TOKEN_HERE"
python app/tests/test_vendor_isolation.py
```

**Expected:**
```
RESULTS: 5 passed, 0 failed
✅ ALL VENDOR ISOLATION TESTS PASSED
Vendor data leakage prevention verified
```

---

## 🎯 What Changed from Phase 2

| Feature | Phase 2 | Phase 3 |
|---------|---------|---------|
| Storage | In-memory | Qdrant collections |
| Search | Mock results | Real cosine similarity |
| Scores | Fake (0.95, 0.90...) | Real (based on similarity) |
| Vendor isolation | Logical | **Structural (collections)** |
| Results | Stored items | Top-K similar items |
| Persistence | Lost on restart | Persistent in Qdrant |

---

## 🔍 How to Verify Phase 3 Works

### 1. Check Collection Created

When you index data, check the response:
```json
{
  "collection": "vendor1_text",  // ← New field
  "vectors_stored": 1,           // ← New field
  "total_items": 1
}
```

### 2. Check Real Similarity Scores

Search results should have varied scores:
```json
{
  "results": [
    {"score": 0.87, ...},  // Real similarity
    {"score": 0.65, ...},  // Not fake sequential scores
    {"score": 0.43, ...}
  ]
}
```

### 3. Check Qdrant ID

Results should include `qdrant_id`:
```json
{
  "metadata": {
    "qdrant_id": "vendor1_p1",
    ...
  }
}
```

---

## ⚠️ Troubleshooting

### "Failed to connect to Qdrant"

**Solution**: Make sure Qdrant is running:
```bash
docker run -p 6333:6333 qdrant/qdrant
```

### "No text data found for vendor"

**Solution**: Index some data first:
```bash
curl.exe -X POST http://localhost:8000/index/text ...
```

### Vendor Isolation Tests Fail

**CRITICAL**: Do not proceed. This indicates data leakage.
- Review `app/db/qdrant.py` collection naming
- Check Qdrant collections: `docker exec -it <container> ls /qdrant/collections`

---

## 🎉 Success Criteria

- [ ] Qdrant running (docker ps shows qdrant container)
- [ ] Server starts without Qdrant connection errors
- [ ] Text indexing creates collection
- [ ] Search returns real similarity scores
- [ ] Vendor isolation tests pass (5/5)
- [ ] No mock data in results

---

## 📊 Collection Naming Convention

Phase 3 uses **structural isolation** through collection naming:

```
Vendor: vendor_001
Modality: text
Collection: vendor_001_text

Vendor: vendor_002  
Modality: image
Collection: vendor_002_image
```

**Key Point**: Different vendors get **different collections**. Cross-vendor queries are structurally impossible!

---

**Phase 3 Ready** when all tests pass! 🚀

