# 🎮 Quick Demo Instructions

## ⚡ Super Fast Start (2 Minutes)

### 1. Start Server

```powershell
# Terminal 1
cd D:\MicroMesh
$env:HF_API_TOKEN = "your_token_here"
$env:QDRANT_PATH = ".\qdrant_storage"
uvicorn app.main:app --reload
```

### 2. Run Demo

```powershell
# Terminal 2
python demo_simple.py
```

**That's it!** Follow the on-screen prompts.

---

## 📋 What Each Demo Does

### `demo_simple.py` (⭐ RECOMMENDED)
- **Interactive**: Press ENTER to advance
- **Visual**: Clear boxes and formatting
- **Step-by-step**: See each operation
- **Time**: ~5 minutes

### `demo_micromesh.py` (Advanced)
- **Comprehensive**: All features
- **Automated**: Runs all tests
- **Detailed**: Full output
- **Time**: ~10 minutes

---

## 🎯 What You'll See

```
1. ✅ Server health check
2. 📦 Index Nike products (3 items)
3. 📦 Index Adidas products (3 items)
4. 🔍 Search Nike collection
5. 🔍 Search Adidas collection
6. 🧠 Semantic search demo
7. 🔒 Vendor isolation test
8. 🤖 RAG context retrieval
```

---

## 💡 Key Moments to Watch

### When Indexing
```
✓ Indexed 3 items
✓ Collection: nike_text
✓ Dimension: 384       ← Text becomes 384 numbers!
```

### When Searching
```
#1 [0.9234] NIKE_001   ← 92% similarity!
#2 [0.8891] NIKE_002
```

### Vendor Isolation
```
Nike searches for "Ultraboost" (Adidas product)
→ Does NOT find Adidas's Ultraboost! ✓
→ Finds Nike alternatives instead
```

---

## 🐛 If Something Goes Wrong

### Server not responding
```powershell
# Check if running
curl http://localhost:8000/health

# Restart server
# Press Ctrl+C in server terminal
# Run uvicorn command again
```

### Rate limit error (429)
```
Wait 1-2 minutes
HuggingFace free tier has limits
```

### Connection error
```powershell
# Make sure server is running first!
# Check Terminal 1 for errors
```

---

## 📚 More Info

- **Detailed Guide**: See `DEMO_GUIDE.md`
- **Visual Explanation**: See `DEMO_DATA_VISUAL.md`
- **API Docs**: http://localhost:8000/docs

---

## 🎉 After the Demo

Try the interactive API:
1. Open http://localhost:8000/docs
2. Try POST /search/text
3. Use vendor_id: "nike"
4. Try different queries!

**Have fun! 🚀**

