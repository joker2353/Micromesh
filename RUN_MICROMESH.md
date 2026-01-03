# 🚀 MicroMesh - Quick Start Guide

## 🧠 WHAT IS MICROMESH?

MicroMesh is a **smart search system** that:
- Understands **meaning** (not just keywords)
- Works with **text** and **images**
- Keeps each vendor's data **completely isolated**

**Analogy:** Like Google Search, but each company has their own private search index that others can't see.

---

## ⚡ QUICK START (3 Steps)

### Step 1: Start with Docker (Recommended)

```powershell
# In PowerShell (as Administrator)
docker compose up --build
```

**What this does:**
- Starts Qdrant (vector database) on port 6333
- Starts MicroMesh API server on port 8000
- Both services talk to each other

**Wait for:** `MicroMesh - Phase 1 Initialized` message

---

### Step 2: Check System Health

Open browser: http://localhost:8000/docs

Or in new terminal:
```powershell
curl http://localhost:8000/health
```

**Expected response:**
```json
{
  "status": "healthy",
  "version": "0.1.0",
  "vendor_isolation": "enforced"
}
```

---

### Step 3: Try It Out!

#### 🔹 **Index Some Data (Add Products)**

```powershell
# Add products for "amazon"
curl -X POST http://localhost:8000/index/text `
  -H "Content-Type: application/json" `
  -d '{
    "vendor_id": "amazon",
    "items": [
      {
        "product_id": "prod_001",
        "text": "Wireless Bluetooth Headphones with Noise Cancellation"
      },
      {
        "product_id": "prod_002",
        "text": "USB-C Charging Cable 6ft"
      }
    ]
  }'
```

**What happens:**
1. MicroMesh sends "Wireless Bluetooth..." to HuggingFace API
2. Gets back 384 numbers representing the meaning
3. Stores in `amazon_text` collection in Qdrant
4. Returns success message

---

#### 🔹 **Search the Data**

```powershell
# Search amazon's products
curl -X POST http://localhost:8000/search/text `
  -H "Content-Type: application/json" `
  -d '{
    "vendor_id": "amazon",
    "query": "cordless audio device",
    "top_k": 5
  }'
```

**Magic Moment:** Even though you searched for "cordless audio device", it finds "Wireless Bluetooth Headphones" because MicroMesh understands they mean similar things!

---

#### 🔹 **Test Vendor Isolation**

```powershell
# Add data for ebay
curl -X POST http://localhost:8000/index/text `
  -H "Content-Type: application/json" `
  -d '{
    "vendor_id": "ebay",
    "items": [
      {
        "product_id": "ebay_001",
        "text": "Vintage Record Player"
      }
    ]
  }'

# Search as amazon - will NOT see ebay's data!
curl -X POST http://localhost:8000/search/text `
  -H "Content-Type: application/json" `
  -d '{
    "vendor_id": "amazon",
    "query": "record player",
    "top_k": 10
  }'
```

**Result:** Amazon search returns ZERO results, even though eBay has a "Record Player"!
This proves **vendor isolation works** - no data leakage! 🔒

---

## 🎯 HOW IT WORKS (Intuitive Explanation)

### **The Flow:**

```
1. INDEX REQUEST
   │
   ├─→ Your Text: "Wireless Bluetooth Headphones"
   │
   ├─→ HuggingFace API converts to: [0.12, -0.45, 0.78, ... 384 numbers]
   │   (These numbers capture the "meaning")
   │
   └─→ Stored in Qdrant:
       Collection: "amazon_text"
       Vector: [0.12, -0.45, ...]
       Metadata: {product_id, text, vendor_id}

2. SEARCH REQUEST
   │
   ├─→ Your Query: "cordless audio device"
   │
   ├─→ HuggingFace converts query: [0.15, -0.43, 0.80, ... 384 numbers]
   │
   ├─→ Qdrant finds SIMILAR vectors in "amazon_text" collection
   │   (using cosine similarity math)
   │
   └─→ Returns: "Wireless Bluetooth Headphones" (Score: 0.89)
       The vectors are similar → Meanings are similar!
```

### **The Math (Simplified):**

```
Vector for "Wireless Headphones":  [0.12, -0.45, 0.78, ...]
Vector for "cordless audio":       [0.15, -0.43, 0.80, ...]
                                      ↑      ↑      ↑
                                   Very similar numbers!

Cosine Similarity = 0.89 (out of 1.0) → Highly similar!
```

---

## 🔒 VENDOR ISOLATION EXPLAINED

### **The Problem:**
If Amazon and eBay both use the same search system, how do we prevent Amazon from seeing eBay's products?

### **MicroMesh's Solution:**

**3 Layers of Protection:**

```
Layer 1: API Validation
    ├─ Every request MUST include vendor_id
    └─ validate_vendor_id() rejects invalid vendors

Layer 2: Separate Collections
    ├─ amazon_text    ← Amazon's data
    ├─ amazon_image
    ├─ ebay_text      ← eBay's data
    └─ ebay_image
    
    No code path can cross between collections!

Layer 3: Double-Check
    ├─ Even inside collection, filter by vendor_id
    └─ If leakage somehow happens, it's blocked
```

**Why This Works:**
- It's not a filter (can be bypassed)
- It's **structural** - physically separate storage
- Like having separate buildings, not just separate rooms in same building!

---

## 🖼️ IMAGE SEARCH (Bonus)

MicroMesh also works with images!

```powershell
# Index an image
curl -X POST http://localhost:8000/index/image `
  -H "Content-Type: application/json" `
  -d '{
    "vendor_id": "amazon",
    "items": [
      {
        "product_id": "img_001",
        "image_url": "https://example.com/headphones.jpg"
      }
    ]
  }'

# Search similar images
curl -X POST http://localhost:8000/search/image `
  -H "Content-Type: application/json" `
  -d '{
    "vendor_id": "amazon",
    "image_ref": "https://example.com/query_headphones.jpg",
    "top_k": 5
  }'
```

**How it works:**
- Uses CLIP model (from OpenAI)
- Converts image → 512 numbers
- Finds visually similar products!

---

## 🧪 RAG Context Retrieval

**RAG** = Retrieval Augmented Generation (for AI chatbots)

```powershell
curl -X POST http://localhost:8000/rag/context `
  -H "Content-Type: application/json" `
  -d '{
    "vendor_id": "amazon",
    "query": "What wireless audio products do we have?",
    "top_k": 3
  }'
```

**Returns:**
```json
{
  "formatted_context": "Context 1: Wireless Bluetooth Headphones...\n\nContext 2: ...",
  "context_items": [...]
}
```

**Use Case:** Feed this context to ChatGPT/Claude to answer customer questions!

---

## 🛠️ ALTERNATIVE: Local Setup (Without Docker)

### Step 1: Start Qdrant
```powershell
# In Terminal 1
.\start_qdrant.ps1
```

### Step 2: Start MicroMesh
```powershell
# In Terminal 2
.\start_server_phase2.ps1
```

---

## 📊 ARCHITECTURE DIAGRAM

```
┌─────────────────────────────────────────────────────────┐
│                    YOUR APPLICATION                      │
│              (curl, Python, JavaScript)                  │
└────────────────────┬────────────────────────────────────┘
                     │ HTTP Requests
                     ▼
┌─────────────────────────────────────────────────────────┐
│                 MICROMESH API (Port 8000)               │
│  ┌────────────────────────────────────────────────────┐ │
│  │  FastAPI Router                                    │ │
│  │  - /index/text, /index/image                       │ │
│  │  - /search/text, /search/image                     │ │
│  │  - /rag/context                                    │ │
│  └───────────────────┬────────────────────────────────┘ │
│                      │                                   │
│  ┌───────────────────▼────────────────────────────────┐ │
│  │  Vendor Isolation (isolation.py)                   │ │
│  │  validate_vendor_id() - CRITICAL SECURITY          │ │
│  └───────────────────┬────────────────────────────────┘ │
│                      │                                   │
│  ┌───────────────────▼────────────────────────────────┐ │
│  │  Retriever (retriever.py)                          │ │
│  │  - Handles indexing & search logic                 │ │
│  └───────────────────┬────────────────────────────────┘ │
└──────────────────────┼──────────────────────────────────┘
                       │
         ┌─────────────┼─────────────┐
         │             │             │
         ▼             ▼             ▼
┌──────────────┐ ┌──────────┐ ┌────────────────┐
│ HuggingFace  │ │  Qdrant  │ │   Collections  │
│   API        │ │ (Port    │ │                │
│              │ │  6333)   │ │ amazon_text    │
│ Text: 384D   │ │          │ │ amazon_image   │
│ Image: 512D  │ │ Vector   │ │ ebay_text      │
│              │ │ Database │ │ ebay_image     │
│ Hosted Free! │ │          │ │ walmart_text   │
└──────────────┘ └──────────┘ └────────────────┘
```

---

## 🎓 KEY CONCEPTS

### **1. Embeddings (The Core Magic)**
- **What:** Converting text/images → numbers
- **Why:** Computers can compare numbers, not meanings
- **How:** Neural networks trained on millions of examples

**Example:**
```
"cat"     → [0.8, 0.2, 0.1, ...]
"kitten"  → [0.82, 0.18, 0.12, ...]  ← Similar!
"car"     → [-0.3, 0.9, -0.5, ...]   ← Different!
```

### **2. Vector Database (Qdrant)**
- **What:** Database optimized for comparing vectors
- **Why:** Finding similar vectors in millions is FAST
- **How:** Special algorithms (HNSW, IVF)

### **3. Cosine Similarity**
- **What:** Math to measure how similar two vectors are
- **Range:** -1 (opposite) to +1 (identical)
- **Formula:** cos(θ) = (A · B) / (||A|| × ||B||)

### **4. Vendor Isolation**
- **What:** Keep each company's data separate
- **Why:** Security, privacy, compliance
- **How:** Separate collections (physical isolation)

---

## 🧪 TESTING

```powershell
# Run all tests
python test_system_comprehensive.py

# Test vendor isolation specifically
python app/tests/test_vendor_isolation.py

# Test embeddings
python test_embedding_providers.py
```

---

## 📚 USEFUL ENDPOINTS

| URL | Purpose |
|-----|---------|
| http://localhost:8000/docs | Interactive API documentation |
| http://localhost:8000/health | Check system status |
| http://localhost:6333/dashboard | Qdrant admin panel |
| http://localhost:8000/ui | Web UI (if available) |

---

## 💡 TIPS & TRICKS

### **1. Check What's Indexed**
```powershell
# Visit Qdrant dashboard
start http://localhost:6333/dashboard
```

### **2. Clear All Data (Fresh Start)**
```powershell
docker compose down -v
docker compose up --build
```

### **3. See Real-Time Logs**
```powershell
docker compose logs -f retriever
```

### **4. Increase Search Accuracy**
- Use longer, more descriptive text
- Index more items (improves relative ranking)
- Use specific queries, not generic ones

---

## ❓ TROUBLESHOOTING

### "HF_API_TOKEN not configured"
**Solution:** Your token is in `start_server_phase2.ps1` already!
Just make sure script is running.

### "Failed to connect to Qdrant"
**Solution:**
```powershell
# Check if Qdrant is running
docker ps

# Restart it
docker compose restart qdrant
```

### "Rate limit exceeded (429)"
**Solution:** HuggingFace free tier has limits.
- Wait 1-2 minutes
- Or upgrade to HF Pro ($9/month)

### Search returns nothing
**Solution:** Index data first!
```powershell
curl -X POST http://localhost:8000/index/text ...
```

---

## 🎯 WHAT'S NEXT?

1. **Understand the code:**
   - Start with `app/main.py` (entry point)
   - Read `app/core/isolation.py` (security)
   - Study `app/core/retriever.py` (main logic)

2. **Customize it:**
   - Change embedding models in `app/config.py`
   - Add new endpoints in `app/api/`
   - Implement custom retrieval logic

3. **Deploy to production:**
   - See `DEPLOYMENT.md` for cloud deployment
   - Add authentication
   - Set up monitoring

---

## 📖 MORE RESOURCES

- **Full Documentation:** `README.md`
- **Architecture Deep-Dive:** `ARCHITECTURE.md`
- **Quick Start:** `QUICKSTART.md`
- **Deployment Guide:** `DEPLOYMENT.md`

---

**Built with ❤️ for reproducible research**

