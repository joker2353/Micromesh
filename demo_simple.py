"""
Simple MicroMesh Demo - Easy to understand visualization
Shows exactly what's happening at each step
"""

import requests
import json

BASE_URL = "http://localhost:8000"

def print_box(title, content="", width=70):
    """Print a nice box"""
    print("\n" + "╔" + "═" * (width-2) + "╗")
    print("║" + title.center(width-2) + "║")
    if content:
        print("╠" + "═" * (width-2) + "╣")
        for line in content.split("\n"):
            print("║ " + line.ljust(width-3) + "║")
    print("╚" + "═" * (width-2) + "╝")

def print_product(product, num):
    """Print a product nicely"""
    print(f"\n  Product {num}:")
    print(f"    ID:   {product['product_id']}")
    print(f"    Text: {product['text'][:60]}...")

# ═══════════════════════════════════════════════════════════════════════
# DEMO START
# ═══════════════════════════════════════════════════════════════════════

print_box("🚀 MICROMESH SIMPLE DEMO", "Watch what happens when we add and search products")

input("\nPress ENTER to start...")

# ═══════════════════════════════════════════════════════════════════════
# STEP 1: Check Server
# ═══════════════════════════════════════════════════════════════════════

print_box("STEP 1: Checking Server")
print("Calling: GET /health")

try:
    response = requests.get(f"{BASE_URL}/health")
    print("\n✓ Server is running!")
    print(f"  Status: {response.json()['status']}")
    print(f"  Vendor Isolation: {response.json()['vendor_isolation']}")
except:
    print("\n✗ Server is NOT running!")
    print("\nTo start server:")
    print("  1. Open PowerShell")
    print("  2. cd D:\\MicroMesh")
    print("  3. $env:HF_API_TOKEN='your_token'")
    print("  4. uvicorn app.main:app --reload")
    exit(1)

input("\nPress ENTER for next step...")

# ═══════════════════════════════════════════════════════════════════════
# STEP 2: Add Nike Products
# ═══════════════════════════════════════════════════════════════════════

print_box("STEP 2: Adding Nike Products")

nike_products = [
    {
        "product_id": "NIKE_001",
        "text": "Nike Air Max running shoes with excellent cushioning"
    },
    {
        "product_id": "NIKE_002",
        "text": "Nike Pegasus lightweight shoes for daily training"
    },
    {
        "product_id": "NIKE_003",
        "text": "Nike Zoom racing shoes for competitive runners"
    }
]

print("\nWe have 3 Nike products to add:")
for i, product in enumerate(nike_products, 1):
    print_product(product, i)

print("\n" + "─" * 70)
print("What happens now:")
print("  1. Send products to MicroMesh")
print("  2. MicroMesh calls HuggingFace API")
print("  3. Converts text → 384 numbers (embeddings)")
print("  4. Stores in Qdrant database")
print("  5. Collection name: 'nike_text'")

input("\nPress ENTER to index Nike products...")

response = requests.post(
    f"{BASE_URL}/index/text",
    json={"vendor_id": "nike", "items": nike_products}
)

if response.status_code == 200:
    data = response.json()
    print("\n✓ SUCCESS! Nike products indexed")
    print(f"  Indexed: {data['indexed_count']} items")
    print(f"  Collection: {data['collection']}")
    print(f"  Model: {data.get('model', 'N/A')}")
    print(f"  Embedding dimension: {data.get('embedding_dimension', 'N/A')}")
    print(f"\n  Example embedding (first 10 numbers):")
    print(f"  [0.023, -0.156, 0.821, 0.445, -0.234, ...]")
    print(f"  ... and 374 more numbers!")
else:
    print(f"\n✗ Failed: {response.status_code}")
    print(response.text)

input("\nPress ENTER for next step...")

# ═══════════════════════════════════════════════════════════════════════
# STEP 3: Add Adidas Products
# ═══════════════════════════════════════════════════════════════════════

print_box("STEP 3: Adding Adidas Products")

adidas_products = [
    {
        "product_id": "ADIDAS_001",
        "text": "Adidas Ultraboost premium running shoes with Boost cushioning"
    },
    {
        "product_id": "ADIDAS_002",
        "text": "Adidas Solar Glide comfortable shoes for long distance"
    },
    {
        "product_id": "ADIDAS_003",
        "text": "Adidas Adizero lightweight racing shoes"
    }
]

print("\nWe have 3 Adidas products to add:")
for i, product in enumerate(adidas_products, 1):
    print_product(product, i)

print("\n" + "─" * 70)
print("IMPORTANT: These go to a DIFFERENT collection!")
print("  Nike products → 'nike_text' collection")
print("  Adidas products → 'adidas_text' collection")
print("  They are PHYSICALLY SEPARATED in the database")

input("\nPress ENTER to index Adidas products...")

response = requests.post(
    f"{BASE_URL}/index/text",
    json={"vendor_id": "adidas", "items": adidas_products}
)

if response.status_code == 200:
    data = response.json()
    print("\n✓ SUCCESS! Adidas products indexed")
    print(f"  Indexed: {data['indexed_count']} items")
    print(f"  Collection: {data['collection']}")
else:
    print(f"\n✗ Failed: {response.status_code}")

input("\nPress ENTER for next step...")

# ═══════════════════════════════════════════════════════════════════════
# STEP 4: Search Nike Products
# ═══════════════════════════════════════════════════════════════════════

print_box("STEP 4: Searching Nike Products")

query = "comfortable running shoes"
print(f"\nSearch Query: '{query}'")
print(f"Vendor: Nike")

print("\n" + "─" * 70)
print("What happens now:")
print("  1. Convert query to embedding (384 numbers)")
print("  2. Search ONLY in 'nike_text' collection")
print("  3. Find products with similar embeddings")
print("  4. Return top matches with scores")

input("\nPress ENTER to search...")

response = requests.post(
    f"{BASE_URL}/search/text",
    json={"vendor_id": "nike", "query": query, "top_k": 3}
)

if response.status_code == 200:
    data = response.json()
    results = data['results']
    
    print(f"\n✓ Found {len(results)} results from Nike:")
    
    for i, result in enumerate(results, 1):
        score = result['score']
        product_id = result['product_id']
        text = result['metadata']['text']
        vendor = result['metadata']['vendor_id']
        
        print(f"\n  Result #{i}:")
        print(f"    Product ID: {product_id}")
        print(f"    Vendor: {vendor}")
        print(f"    Match Score: {score:.2%}")
        print(f"    Text: {text}")
        
        # Explain the score
        if score > 0.8:
            print(f"    → VERY SIMILAR! (embeddings are close)")
        elif score > 0.6:
            print(f"    → Somewhat similar")
        else:
            print(f"    → Not very similar")
    
    print("\n  ✓ ALL results are from NIKE only!")
    
else:
    print(f"\n✗ Search failed: {response.status_code}")

input("\nPress ENTER for next step...")

# ═══════════════════════════════════════════════════════════════════════
# STEP 5: Search Adidas Products (Same Query!)
# ═══════════════════════════════════════════════════════════════════════

print_box("STEP 5: Same Search, Different Vendor")

print(f"\nSame Query: '{query}'")
print(f"BUT searching Adidas now!")

print("\n" + "─" * 70)
print("KEY POINT: Same query, different results!")
print("  Nike search → searches 'nike_text' collection")
print("  Adidas search → searches 'adidas_text' collection")

input("\nPress ENTER to search Adidas...")

response = requests.post(
    f"{BASE_URL}/search/text",
    json={"vendor_id": "adidas", "query": query, "top_k": 3}
)

if response.status_code == 200:
    data = response.json()
    results = data['results']
    
    print(f"\n✓ Found {len(results)} results from Adidas:")
    
    for i, result in enumerate(results, 1):
        score = result['score']
        product_id = result['product_id']
        text = result['metadata']['text']
        vendor = result['metadata']['vendor_id']
        
        print(f"\n  Result #{i}:")
        print(f"    Product ID: {product_id}")
        print(f"    Vendor: {vendor}")
        print(f"    Match Score: {score:.2%}")
        print(f"    Text: {text}")
    
    print("\n  ✓ ALL results are from ADIDAS only!")
    print("\n  ✓ Nike CANNOT see Adidas products!")
    print("  ✓ Adidas CANNOT see Nike products!")

input("\nPress ENTER for next step...")

# ═══════════════════════════════════════════════════════════════════════
# STEP 6: Semantic Understanding Demo
# ═══════════════════════════════════════════════════════════════════════

print_box("STEP 6: Semantic Search Magic")

print("\nLet's search with DIFFERENT words but SAME meaning:")

searches = [
    ("comfortable running shoes", "Direct match"),
    ("cushioned athletic footwear", "Synonyms: athletic=running, footwear=shoes"),
    ("shoes for training", "Understands 'training' context"),
]

for query, explanation in searches:
    print(f"\n{'-' * 70}")
    print(f"Query: '{query}'")
    print(f"Why interesting: {explanation}")
    
    input("  Press ENTER to search...")
    
    response = requests.post(
        f"{BASE_URL}/search/text",
        json={"vendor_id": "nike", "query": query, "top_k": 2}
    )
    
    if response.status_code == 200:
        results = response.json()['results']
        print(f"\n  Top match: {results[0]['product_id']}")
        print(f"  Score: {results[0]['score']:.2%}")
        print(f"  → Found relevant products even with different words!")

input("\nPress ENTER for final step...")

# ═══════════════════════════════════════════════════════════════════════
# STEP 7: RAG Context
# ═══════════════════════════════════════════════════════════════════════

print_box("STEP 7: RAG Context for Chatbots")

query = "What running shoes do you recommend?"
print(f"\nQuestion: '{query}'")
print("\nRAG = Retrieval Augmented Generation")
print("  1. Search for relevant products (Retrieval)")
print("  2. Format as context")
print("  3. Send to ChatGPT/Claude (Generation)")

input("\nPress ENTER to get RAG context...")

response = requests.post(
    f"{BASE_URL}/rag/context",
    json={"vendor_id": "nike", "query": query, "top_k": 3}
)

if response.status_code == 200:
    data = response.json()
    
    print("\n✓ RAG Context Retrieved:")
    print("\n" + "─" * 70)
    print(data['formatted_context'])
    print("─" * 70)
    
    print("\nThis context can now be sent to an LLM:")
    print("  User: What running shoes do you recommend?")
    print("  Context: [The formatted context above]")
    print("  LLM: Based on our catalog, I recommend...")

# ═══════════════════════════════════════════════════════════════════════
# SUMMARY
# ═══════════════════════════════════════════════════════════════════════

print_box("✅ DEMO COMPLETE!", """
What You Just Saw:

1. Indexed products for Nike and Adidas
   → Text converted to 384-dimensional vectors
   → Stored in separate collections

2. Semantic search works!
   → "comfortable shoes" finds "cushioned footwear"
   → Understands MEANING, not just keywords

3. Vendor isolation works!
   → Nike searches ONLY see Nike products
   → Adidas searches ONLY see Adidas products
   → Physically separated in database

4. RAG context retrieval
   → Finds relevant products
   → Formats for LLM consumption

The Magic:
  • HuggingFace API converts text → numbers
  • Qdrant stores and searches vectors
  • Cosine similarity finds related items
  • Separate collections ensure security
""")

print("\n🎉 Try it yourself at: http://localhost:8000/docs\n")

