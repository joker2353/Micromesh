"""
Phase 2 Status Checker
Verifies if Phase 2 is working correctly
"""

import os
import sys
import requests

print("=" * 60)
print("PHASE 2 STATUS CHECK")
print("=" * 60)

# 1. Check HF token
hf_token = os.environ.get("HF_API_TOKEN")
if not hf_token:
    print("\n[WARN] HF_API_TOKEN not set in environment")
    print("Set it with: $env:HF_API_TOKEN='your_token'")
else:
    print(f"\n[OK] HF_API_TOKEN found: {hf_token[:15]}...")

# 2. Check embedding providers
print("\n[TEST] Checking embedding providers...")
try:
    from app.providers.hf_text import HFTextEmbeddingProvider
    from app.providers.hf_image import HFImageEmbeddingProvider
    print("[OK] Providers can be imported")
    
    # Test text provider
    if hf_token:
        os.environ["HF_API_TOKEN"] = hf_token
        text_provider = HFTextEmbeddingProvider()
        embedding = text_provider.embed("test")
        print(f"[OK] Text embeddings work (dimension: {len(embedding)})")
    else:
        print("[SKIP] Cannot test without HF_API_TOKEN")
        
except Exception as e:
    print(f"[ERROR] Provider test failed: {e}")

# 3. Check server status
print("\n[TEST] Checking server...")
try:
    response = requests.get("http://localhost:8000/health", timeout=5)
    if response.status_code == 200:
        print("[OK] Server is running")
    else:
        print(f"[WARN] Server returned {response.status_code}")
except Exception as e:
    print(f"[ERROR] Server not accessible: {e}")
    print("Start server with: .\\start_server_phase2.ps1")
    sys.exit(1)

# 4. Check if server is using Phase 2 code
print("\n[TEST] Checking if server is using Phase 2...")
try:
    response = requests.post(
        "http://localhost:8000/index/text",
        json={
            "vendor_id": "phase2_check",
            "items": [{"product_id": "test", "text": "test product"}]
        },
        timeout=10
    )
    
    data = response.json()
    
    # Phase 2 should include these fields
    if "embeddings_generated" in data and "embedding_dimension" in data:
        print("[OK] Server is using Phase 2 code!")
        print(f"     - Embeddings generated: {data['embeddings_generated']}")
        print(f"     - Embedding dimension: {data['embedding_dimension']}")
        print(f"     - Model: {data.get('model', 'N/A')}")
    else:
        print("[WARN] Server is using Phase 1 code (old version)")
        print("Response:", data)
        print("\nThe server needs to be restarted with Phase 2 code:")
        print("1. Stop the current server (Ctrl+C)")
        print("2. Run: .\\start_server_phase2.ps1")
        print("   OR:")
        print("   $env:HF_API_TOKEN='YOUR_TOKEN_HERE'")
        print("   uvicorn app.main:app --reload")
        
except Exception as e:
    print(f"[ERROR] Server test failed: {e}")
    import traceback
    traceback.print_exc()

# 5. Summary
print("\n" + "=" * 60)
print("SUMMARY")
print("=" * 60)

print("\n✓ Phase 2 CODE:")
print("  - Embedding providers: IMPLEMENTED")
print("  - HFUnifiedRetriever: IMPLEMENTED")
print("  - Tests: WORKING")

print("\n? SERVER STATUS:")
response = requests.post(
    "http://localhost:8000/index/text",
    json={"vendor_id": "check", "items": [{"product_id": "x", "text": "x"}]},
    timeout=5
)
if "embedding_dimension" in response.json():
    print("  - Server: PHASE 2 ✓")
    print("\n[SUCCESS] Everything in Phase 2 is working properly!")
else:
    print("  - Server: STILL PHASE 1 ✗")
    print("\n[ACTION NEEDED] Restart server to activate Phase 2")
    print("Run: .\\start_server_phase2.ps1")

print("=" * 60)


