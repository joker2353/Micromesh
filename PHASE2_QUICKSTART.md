# Phase 2 Quick Start - Hugging Face Embeddings

## 🚀 Start Server with Phase 2 Code

### Option 1: PowerShell Script (Easiest)

```powershell
.\start_server_phase2.ps1
```

### Option 2: Manual Start

```powershell
# Set HF token
$env:HF_API_TOKEN="YOUR_TOKEN_HERE"

# Start server
cd D:\MicroMesh
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

You should see:
```
Phase 2: Hugging Face embeddings active
- Real text embeddings (all-MiniLM-L6-v2)
- Real image embeddings (clip-vit-base-patch32)
```

---

## 🧪 Test Phase 2

### 1. Test Providers Directly

```powershell
$env:HF_API_TOKEN="YOUR_TOKEN_HERE"
python test_embedding_providers.py
```

**Expected**: Text embeddings work (384-dim, L2-normalized)

### 2. Test Full Integration

```powershell
# In another terminal (server must be running)
$env:HF_API_TOKEN="YOUR_TOKEN_HERE"
python test_phase2.py
```

**Expected**: 7-8 tests pass (image may fail due to cold start)

---

## 📝 Quick API Test

### Index Text with Real Embeddings

```powershell
curl -X POST http://localhost:8000/index/text `
  -H "Content-Type: application/json" `
  -d '{
    "vendor_id": "demo",
    "items": [
      {
        "product_id": "p1",
        "text": "Wireless Bluetooth Headphones"
      }
    ]
  }'
```

**New Response Fields**:
```json
{
  "embeddings_generated": 1,
  "embedding_dimension": 384,
  "model": "sentence-transformers/all-MiniLM-L6-v2"
}
```

### Search with Query Embedding

```powershell
curl -X POST http://localhost:8000/search/text `
  -H "Content-Type: application/json" `
  -d '{
    "vendor_id": "demo",
    "query": "wireless audio",
    "top_k": 5
  }'
```

**Check Response**:
- Look for `query_embedding_info` in results
- Should show `dimension: 384`

---

## ⚠️ Troubleshooting

### "HF_API_TOKEN not configured"

**Solution**: Set the environment variable before starting server
```powershell
$env:HF_API_TOKEN="YOUR_TOKEN_HERE"
```

### "Rate limit exceeded" (HTTP 429)

**Solution**: Wait 1-2 minutes, HF free tier has limits

### "Model is loading" (HTTP 503)

**Solution**: Wait 10-20 seconds and retry, model is cold-starting

### Image embeddings fail

**Solution**: Normal on first use. Try text embeddings first, images need warm-up

---

## 🎯 What Changed from Phase 1

### Visible Changes

1. **Indexing returns embedding info** (dimension, model name)
2. **Search results include query embedding metadata**
3. **RAG responses include embedding model info**
4. **Startup message says "Phase 2"**

### Under the Hood

1. **Real HF API calls** during indexing
2. **Real query embeddings** during search
3. **384-dim vectors** for text (L2-normalized)
4. **512-dim vectors** for images (L2-normalized)

### Still Mock (Until Phase 3)

- Search results (no similarity computation yet)
- Storage (in-memory only)
- Retrieval (returns indexed items, not similarity-based)

---

## 📊 Performance Expectations

### Text Embedding

- **First request**: 1-2 seconds (model loading)
- **Subsequent requests**: 200-500ms
- **Batch of 10**: 2-5 seconds

### Image Embedding

- **First request**: 2-5 seconds (slower cold start)
- **Subsequent requests**: 500ms-1s
- May fail on very first use (retry once)

---

## ✅ Success Checklist

- [ ] Server starts without errors
- [ ] Startup message says "Phase 2"
- [ ] Text indexing returns `embedding_dimension: 384`
- [ ] Search includes `query_embedding_info`
- [ ] `test_embedding_providers.py` passes
- [ ] No hardcoded API keys visible
- [ ] Vendor isolation still enforced

---

## 🚀 Next Steps

Once Phase 2 is working:

1. **Explore API** at http://localhost:8000/docs
2. **Test different queries** to see embeddings generated
3. **Check logs** to see HF API calls
4. **Review Phase 3 plan** (Qdrant vector DB)

---

## 🎉 You're Ready!

Phase 2 is complete when:
- ✅ Text embeddings generate successfully
- ✅ Query embeddings work in search
- ✅ API responses include embedding metadata
- ✅ Vendor isolation maintained

**Ready for Phase 3?** Say "Start Phase 3" to add Qdrant vector database!


