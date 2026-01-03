"""
MicroMesh Live Demo
Shows the system working with real dummy data
"""

import requests
import json
import time
from typing import Dict, List

# Configuration
BASE_URL = "http://localhost:8000"
COLORS = {
    'HEADER': '\033[95m',
    'BLUE': '\033[94m',
    'CYAN': '\033[96m',
    'GREEN': '\033[92m',
    'YELLOW': '\033[93m',
    'RED': '\033[91m',
    'END': '\033[0m',
    'BOLD': '\033[1m',
    'UNDERLINE': '\033[4m'
}

def print_header(text: str):
    """Print a fancy header"""
    print("\n" + "=" * 80)
    print(f"{COLORS['HEADER']}{COLORS['BOLD']}{text}{COLORS['END']}")
    print("=" * 80)

def print_step(step: int, text: str):
    """Print a step"""
    print(f"\n{COLORS['CYAN']}[STEP {step}]{COLORS['END']} {COLORS['BOLD']}{text}{COLORS['END']}")

def print_success(text: str):
    """Print success message"""
    print(f"{COLORS['GREEN']}✓ {text}{COLORS['END']}")

def print_warning(text: str):
    """Print warning message"""
    print(f"{COLORS['YELLOW']}⚠ {text}{COLORS['END']}")

def print_error(text: str):
    """Print error message"""
    print(f"{COLORS['RED']}✗ {text}{COLORS['END']}")

def print_json(data: Dict, indent: int = 2):
    """Print JSON with colors"""
    formatted = json.dumps(data, indent=indent)
    print(f"{COLORS['BLUE']}{formatted}{COLORS['END']}")

# Dummy Data
NIKE_PRODUCTS = [
    {
        "product_id": "NIKE_AIR_MAX_2024",
        "text": "Nike Air Max 2024 running shoes with responsive cushioning and breathable mesh upper"
    },
    {
        "product_id": "NIKE_PEGASUS_40",
        "text": "Nike Pegasus 40 lightweight running shoes perfect for daily training and long distance"
    },
    {
        "product_id": "NIKE_REACT_INFINITY",
        "text": "Nike React Infinity Run comfortable running shoes designed to reduce injury risk"
    },
    {
        "product_id": "NIKE_ZOOM_FLY",
        "text": "Nike Zoom Fly racing shoes with carbon fiber plate for maximum speed and energy return"
    },
    {
        "product_id": "NIKE_FREE_RUN",
        "text": "Nike Free Run flexible barefoot-style running shoes for natural movement"
    }
]

ADIDAS_PRODUCTS = [
    {
        "product_id": "ADIDAS_ULTRABOOST_23",
        "text": "Adidas Ultraboost 23 premium running shoes with responsive Boost cushioning technology"
    },
    {
        "product_id": "ADIDAS_SOLARGLIDE",
        "text": "Adidas Solar Glide long-distance running shoes with stable support and comfort"
    },
    {
        "product_id": "ADIDAS_SUPERNOVA",
        "text": "Adidas Supernova everyday running shoes perfect for training and casual runs"
    },
    {
        "product_id": "ADIDAS_ADIZERO_BOSTON",
        "text": "Adidas Adizero Boston racing shoes lightweight design for competitive runners"
    },
    {
        "product_id": "ADIDAS_TERREX_TRAIL",
        "text": "Adidas Terrex trail running shoes with aggressive grip for off-road adventures"
    }
]

APPLE_PRODUCTS = [
    {
        "product_id": "AIRPODS_PRO_2",
        "text": "Apple AirPods Pro 2nd generation with active noise cancellation and spatial audio"
    },
    {
        "product_id": "AIRPODS_MAX",
        "text": "Apple AirPods Max over-ear headphones with premium sound quality and adaptive EQ"
    },
    {
        "product_id": "IPHONE_15_PRO",
        "text": "Apple iPhone 15 Pro with titanium design and advanced camera system"
    },
    {
        "product_id": "MACBOOK_PRO_M3",
        "text": "Apple MacBook Pro with M3 chip powerful laptop for professional creative work"
    },
    {
        "product_id": "APPLE_WATCH_SERIES_9",
        "text": "Apple Watch Series 9 smartwatch with health tracking and fitness features"
    }
]


def check_health():
    """Check if MicroMesh is running"""
    print_step(0, "Checking MicroMesh Server...")
    try:
        response = requests.get(f"{BASE_URL}/health", timeout=5)
        if response.status_code == 200:
            data = response.json()
            print_success(f"Server is {data['status']}")
            print_success(f"Version: {data['version']}")
            print_success(f"Vendor Isolation: {data['vendor_isolation']}")
            return True
        else:
            print_error(f"Server returned status code: {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print_error("Cannot connect to MicroMesh server!")
        print_warning(f"Make sure server is running at {BASE_URL}")
        print_warning("Run: uvicorn app.main:app --reload")
        return False
    except Exception as e:
        print_error(f"Error: {e}")
        return False


def index_vendor_products(vendor_id: str, products: List[Dict]):
    """Index products for a vendor"""
    print_step("?", f"Indexing {len(products)} products for {vendor_id.upper()}...")
    
    try:
        response = requests.post(
            f"{BASE_URL}/index/text",
            json={"vendor_id": vendor_id, "items": products},
            timeout=60
        )
        
        if response.status_code == 200:
            data = response.json()
            print_success(f"Indexed {data['indexed_count']} items")
            print_success(f"Collection: {data['collection']}")
            print_success(f"Model: {data.get('model', 'N/A')}")
            print_success(f"Dimension: {data.get('embedding_dimension', 'N/A')}")
            print_success(f"Total items: {data.get('total_items', 'N/A')}")
            return True
        else:
            print_error(f"Failed: {response.status_code}")
            print_json(response.json())
            return False
    except Exception as e:
        print_error(f"Error: {e}")
        return False


def search_products(vendor_id: str, query: str, top_k: int = 3):
    """Search products for a vendor"""
    print(f"\n{COLORS['YELLOW']}🔍 Searching in {vendor_id.upper()}: '{query}'{COLORS['END']}")
    
    try:
        response = requests.post(
            f"{BASE_URL}/search/text",
            json={"vendor_id": vendor_id, "query": query, "top_k": top_k},
            timeout=30
        )
        
        if response.status_code == 200:
            data = response.json()
            results = data.get('results', [])
            
            if results:
                print_success(f"Found {len(results)} results:")
                for i, result in enumerate(results, 1):
                    score = result['score']
                    product_id = result['product_id']
                    text = result['metadata'].get('text', 'N/A')
                    
                    # Color code by score
                    if score > 0.8:
                        color = COLORS['GREEN']
                    elif score > 0.6:
                        color = COLORS['YELLOW']
                    else:
                        color = COLORS['RED']
                    
                    print(f"\n  {color}#{i} [{score:.4f}] {product_id}{COLORS['END']}")
                    print(f"     {text[:80]}...")
            else:
                print_warning("No results found")
            return data
        else:
            print_error(f"Search failed: {response.status_code}")
            print_json(response.json())
            return None
    except Exception as e:
        print_error(f"Error: {e}")
        return None


def test_vendor_isolation():
    """Test that vendor isolation is working"""
    print_header("🔒 TESTING VENDOR ISOLATION")
    
    # Nike searches for Nike products
    print_step("A", "Nike searches in their own collection")
    results = search_products("nike", "comfortable running shoes", top_k=3)
    
    if results and results['results']:
        vendors = set(r['metadata']['vendor_id'] for r in results['results'])
        if vendors == {'nike'}:
            print_success("✓ ALL results belong to Nike only!")
        else:
            print_error(f"✗ LEAKAGE DETECTED! Found vendors: {vendors}")
    
    # Adidas searches for Adidas products
    print_step("B", "Adidas searches in their own collection")
    results = search_products("adidas", "comfortable running shoes", top_k=3)
    
    if results and results['results']:
        vendors = set(r['metadata']['vendor_id'] for r in results['results'])
        if vendors == {'adidas'}:
            print_success("✓ ALL results belong to Adidas only!")
        else:
            print_error(f"✗ LEAKAGE DETECTED! Found vendors: {vendors}")
    
    # Cross-vendor test: Nike query won't find Adidas
    print_step("C", "Cross-vendor test: Nike searches for 'Ultraboost' (Adidas product)")
    results = search_products("nike", "ultraboost shoes", top_k=5)
    
    if results:
        # Should find Nike shoes (not exact match) but NO Adidas
        vendors = set(r['metadata']['vendor_id'] for r in results['results'])
        has_ultraboost = any('ultraboost' in r['product_id'].lower() for r in results['results'])
        
        if not has_ultraboost and vendors <= {'nike'}:
            print_success("✓ Nike CANNOT see Adidas's Ultraboost! Isolation working!")
        else:
            print_error("✗ SECURITY BREACH! Nike can see Adidas products!")


def test_rag_context():
    """Test RAG context retrieval"""
    print_header("🤖 RAG CONTEXT RETRIEVAL")
    
    print_step("?", "Retrieving RAG context for chatbot")
    
    query = "What are your best running shoes for marathon training?"
    print(f"\n{COLORS['YELLOW']}Question: {query}{COLORS['END']}")
    
    try:
        response = requests.post(
            f"{BASE_URL}/rag/context",
            json={"vendor_id": "nike", "query": query, "top_k": 3},
            timeout=30
        )
        
        if response.status_code == 200:
            data = response.json()
            
            print_success(f"Retrieved {len(data['context_items'])} context items")
            print(f"\n{COLORS['CYAN']}Formatted Context for LLM:{COLORS['END']}")
            print(f"{COLORS['BLUE']}{'-' * 80}{COLORS['END']}")
            print(data['formatted_context'])
            print(f"{COLORS['BLUE']}{'-' * 80}{COLORS['END']}")
            
            print(f"\n{COLORS['GREEN']}💡 This context can now be sent to ChatGPT/Claude!{COLORS['END']}")
            return True
        else:
            print_error(f"Failed: {response.status_code}")
            return False
    except Exception as e:
        print_error(f"Error: {e}")
        return False


def demonstrate_semantic_search():
    """Show how semantic search works vs keyword search"""
    print_header("🧠 SEMANTIC SEARCH DEMONSTRATION")
    
    queries = [
        ("lightweight athletic footwear", "Similar to 'running shoes' but different words"),
        ("marathon training gear", "Understands context about long-distance running"),
        ("shoes for speed", "Understands 'racing' concept"),
        ("comfortable daily runners", "Understands 'training' vs 'racing')"),
    ]
    
    for i, (query, explanation) in enumerate(queries, 1):
        print_step(i, f"Query: '{query}'")
        print(f"   {COLORS['BLUE']}Why interesting: {explanation}{COLORS['END']}")
        search_products("nike", query, top_k=2)
        time.sleep(1)  # Avoid rate limiting


def main():
    """Run the complete demo"""
    print_header("🚀 MICROMESH LIVE DEMO")
    print(f"{COLORS['CYAN']}This demo will:{COLORS['END']}")
    print("  1. Check server health")
    print("  2. Index products for 3 vendors (Nike, Adidas, Apple)")
    print("  3. Perform semantic searches")
    print("  4. Test vendor isolation")
    print("  5. Demonstrate RAG context retrieval")
    
    input(f"\n{COLORS['YELLOW']}Press ENTER to start...{COLORS['END']}")
    
    # Step 0: Check health
    if not check_health():
        return
    
    # Step 1: Index Nike products
    print_header("📦 PHASE 1: INDEXING PRODUCTS")
    time.sleep(1)
    
    print_step(1, "Indexing NIKE products")
    if not index_vendor_products("nike", NIKE_PRODUCTS):
        print_error("Failed to index Nike products")
        return
    time.sleep(2)
    
    # Step 2: Index Adidas products
    print_step(2, "Indexing ADIDAS products")
    if not index_vendor_products("adidas", ADIDAS_PRODUCTS):
        print_error("Failed to index Adidas products")
        return
    time.sleep(2)
    
    # Step 3: Index Apple products
    print_step(3, "Indexing APPLE products")
    if not index_vendor_products("apple", APPLE_PRODUCTS):
        print_error("Failed to index Apple products")
        return
    time.sleep(2)
    
    # Phase 2: Search demonstrations
    print_header("🔍 PHASE 2: SEMANTIC SEARCH")
    time.sleep(1)
    
    print_step(1, "Basic search: Nike running shoes")
    search_products("nike", "comfortable running shoes", top_k=3)
    time.sleep(2)
    
    print_step(2, "Basic search: Adidas running shoes")
    search_products("adidas", "cushioned training shoes", top_k=3)
    time.sleep(2)
    
    print_step(3, "Different domain: Apple audio products")
    search_products("apple", "wireless headphones with noise cancellation", top_k=2)
    time.sleep(2)
    
    # Phase 3: Semantic understanding
    demonstrate_semantic_search()
    time.sleep(2)
    
    # Phase 4: Vendor isolation
    test_vendor_isolation()
    time.sleep(2)
    
    # Phase 5: RAG
    test_rag_context()
    
    # Summary
    print_header("✅ DEMO COMPLETE")
    print(f"\n{COLORS['GREEN']}What you just saw:{COLORS['END']}")
    print("  ✓ Real embeddings via HuggingFace API")
    print("  ✓ Vector storage in Qdrant")
    print("  ✓ Semantic similarity search (meaning, not keywords)")
    print("  ✓ Strict vendor isolation (Nike can't see Adidas)")
    print("  ✓ RAG context retrieval for LLMs")
    
    print(f"\n{COLORS['CYAN']}Key Insights:{COLORS['END']}")
    print("  • 'lightweight footwear' finds 'running shoes' (understands synonyms)")
    print("  • 'marathon training' finds long-distance shoes (understands context)")
    print("  • Nike searches NEVER return Adidas products (structural isolation)")
    print("  • Same query to different vendors = different results")
    
    print(f"\n{COLORS['YELLOW']}Try your own searches at:{COLORS['END']}")
    print(f"  {BASE_URL}/docs")
    print("\n")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n\n{COLORS['YELLOW']}Demo interrupted by user{COLORS['END']}")
    except Exception as e:
        print_error(f"Unexpected error: {e}")
        import traceback
        traceback.print_exc()

