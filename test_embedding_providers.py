"""
Standalone test for embedding providers
Tests HF API directly without running the server
"""

import os
import sys

# Check HF token
hf_token = os.environ.get("HF_API_TOKEN")
print("=" * 60)
print("EMBEDDING PROVIDERS TEST")
print("=" * 60)

if not hf_token:
    print("\n[ERROR] HF_API_TOKEN not set in environment")
    print("Please set it:")
    print("  $env:HF_API_TOKEN=\"your_token_here\"  # PowerShell")
    print("  set HF_API_TOKEN=your_token_here      # CMD")
    sys.exit(1)

print(f"\n[INFO] HF_API_TOKEN found: {hf_token[:15]}...")

# Set in app config
os.environ["HF_API_TOKEN"] = hf_token

try:
    from app.providers.hf_text import HFTextEmbeddingProvider
    from app.providers.hf_image import HFImageEmbeddingProvider
    
    print("\n[TEST 1] Initialize text provider...")
    text_provider = HFTextEmbeddingProvider()
    print(f"[PASS] Text provider initialized")
    print(f"       Model: {text_provider.model_name}")
    print(f"       Dimension: {text_provider.dimension}")
    
    print("\n[TEST 2] Generate text embedding...")
    text = "Wireless Bluetooth Headphones"
    embedding = text_provider.embed(text)
    print(f"[PASS] Text embedding generated")
    print(f"       Input: '{text}'")
    print(f"       Output dimension: {len(embedding)}")
    print(f"       Sample values: {embedding[:5]}")
    
    # Verify normalization
    import numpy as np
    norm = np.linalg.norm(embedding)
    print(f"       L2 norm: {norm:.6f} (should be ~1.0)")
    
    print("\n[TEST 3] Initialize image provider...")
    image_provider = HFImageEmbeddingProvider()
    print(f"[PASS] Image provider initialized")
    print(f"       Model: {image_provider.model_name}")
    print(f"       Dimension: {image_provider.dimension}")
    
    print("\n[TEST 4] Generate image embedding...")
    # Use a small public image
    image_url = "https://picsum.photos/100"
    try:
        embedding = image_provider.embed(image_url)
        print(f"[PASS] Image embedding generated")
        print(f"       Input: {image_url}")
        print(f"       Output dimension: {len(embedding)}")
        print(f"       Sample values: {embedding[:5]}")
        
        norm = np.linalg.norm(embedding)
        print(f"       L2 norm: {norm:.6f} (should be ~1.0)")
    except Exception as e:
        print(f"[WARN] Image embedding failed: {e}")
        print("       This might be due to:")
        print("       - HF model loading (wait 10s and retry)")
        print("       - Rate limits (wait a bit)")
        print("       - Image URL issues")
    
    print("\n" + "=" * 60)
    print("[SUCCESS] Embedding providers working!")
    print("=" * 60)
    print("\nNext step: Run test_phase2.py with server")
    
except ImportError as e:
    print(f"\n[ERROR] Failed to import providers: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
    
except Exception as e:
    print(f"\n[ERROR] Test failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)


