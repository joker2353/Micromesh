"""
Phase 1 Test Script (Windows-compatible)
Quick validation of all endpoints and vendor isolation
"""

import requests
import json
import sys

BASE_URL = "http://localhost:8000"


def test_health():
    """Test health endpoint"""
    print("\n[TEST] Testing health endpoint...")
    try:
        response = requests.get(f"{BASE_URL}/health")
        print(f"Status: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        assert response.status_code == 200
        assert response.json()["vendor_isolation"] == "enforced"
        print("[PASS] Health check passed")
        return True
    except Exception as e:
        print(f"[FAIL] Health check failed: {e}")
        return False


def test_vendor_isolation_missing():
    """Test that missing vendor_id is rejected"""
    print("\n[TEST] Testing vendor isolation (missing vendor_id)...")
    try:
        response = requests.post(
            f"{BASE_URL}/search/text",
            json={"query": "test", "top_k": 5}
        )
        print(f"Status: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        assert response.status_code == 422  # Validation error
        print("[PASS] Missing vendor_id rejected")
        return True
    except Exception as e:
        print(f"[FAIL] Test failed: {e}")
        return False


def test_index_text():
    """Test text indexing"""
    print("\n[TEST] Testing text indexing...")
    try:
        response = requests.post(
            f"{BASE_URL}/index/text",
            json={
                "vendor_id": "test_vendor_001",
                "items": [
                    {
                        "product_id": "prod_123",
                        "text": "Wireless Bluetooth Headphones",
                        "description": "High-quality audio"
                    },
                    {
                        "product_id": "prod_456",
                        "text": "USB-C Cable",
                        "description": "Fast charging cable"
                    }
                ]
            }
        )
        print(f"Status: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        assert response.status_code == 201
        assert response.json()["indexed_count"] == 2
        print("[PASS] Text indexing successful")
        return True
    except Exception as e:
        print(f"[FAIL] Test failed: {e}")
        return False


def test_index_image():
    """Test image indexing"""
    print("\n[TEST] Testing image indexing...")
    try:
        response = requests.post(
            f"{BASE_URL}/index/image",
            json={
                "vendor_id": "test_vendor_001",
                "items": [
                    {
                        "product_id": "prod_123",
                        "image_url": "https://example.com/headphones.jpg"
                    }
                ]
            }
        )
        print(f"Status: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        assert response.status_code == 201
        assert response.json()["indexed_count"] == 1
        print("[PASS] Image indexing successful")
        return True
    except Exception as e:
        print(f"[FAIL] Test failed: {e}")
        return False


def test_search_text():
    """Test text search"""
    print("\n[TEST] Testing text search...")
    try:
        response = requests.post(
            f"{BASE_URL}/search/text",
            json={
                "vendor_id": "test_vendor_001",
                "query": "wireless headphones",
                "top_k": 5
            }
        )
        print(f"Status: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        assert response.status_code == 200
        assert response.json()["vendor_id"] == "test_vendor_001"
        assert len(response.json()["results"]) > 0
        print("[PASS] Text search successful")
        return True
    except Exception as e:
        print(f"[FAIL] Test failed: {e}")
        return False


def test_search_image():
    """Test image search"""
    print("\n[TEST] Testing image search...")
    try:
        response = requests.post(
            f"{BASE_URL}/search/image",
            json={
                "vendor_id": "test_vendor_001",
                "image_ref": "https://example.com/query.jpg",
                "top_k": 5
            }
        )
        print(f"Status: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        assert response.status_code == 200
        assert response.json()["vendor_id"] == "test_vendor_001"
        print("[PASS] Image search successful")
        return True
    except Exception as e:
        print(f"[FAIL] Test failed: {e}")
        return False


def test_rag_context():
    """Test RAG context retrieval"""
    print("\n[TEST] Testing RAG context...")
    try:
        response = requests.post(
            f"{BASE_URL}/rag/context",
            json={
                "vendor_id": "test_vendor_001",
                "query": "What are the best wireless headphones?",
                "top_k": 3
            }
        )
        print(f"Status: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        assert response.status_code == 200
        assert response.json()["vendor_id"] == "test_vendor_001"
        assert "formatted_context" in response.json()
        print("[PASS] RAG context successful")
        return True
    except Exception as e:
        print(f"[FAIL] Test failed: {e}")
        return False


def test_vendor_isolation():
    """Test vendor isolation - different vendors shouldn't see each other's data"""
    print("\n[TEST] Testing vendor isolation (cross-vendor)...")
    try:
        # Index data for vendor A
        requests.post(
            f"{BASE_URL}/index/text",
            json={
                "vendor_id": "vendor_A",
                "items": [
                    {"product_id": "prod_A1", "text": "Vendor A Product"}
                ]
            }
        )
        
        # Index data for vendor B
        requests.post(
            f"{BASE_URL}/index/text",
            json={
                "vendor_id": "vendor_B",
                "items": [
                    {"product_id": "prod_B1", "text": "Vendor B Product"}
                ]
            }
        )
        
        # Vendor A searches
        response_a = requests.post(
            f"{BASE_URL}/search/text",
            json={
                "vendor_id": "vendor_A",
                "query": "product",
                "top_k": 10
            }
        )
        
        # Vendor B searches
        response_b = requests.post(
            f"{BASE_URL}/search/text",
            json={
                "vendor_id": "vendor_B",
                "query": "product",
                "top_k": 10
            }
        )
        
        results_a = response_a.json()["results"]
        results_b = response_b.json()["results"]
        
        # Check that vendor A only sees vendor A data
        for result in results_a:
            vendor_in_result = result["metadata"]["vendor_id"]
            assert vendor_in_result == "vendor_A", f"Vendor A saw data from {vendor_in_result}!"
        
        # Check that vendor B only sees vendor B data
        for result in results_b:
            vendor_in_result = result["metadata"]["vendor_id"]
            assert vendor_in_result == "vendor_B", f"Vendor B saw data from {vendor_in_result}!"
        
        print("[PASS] Vendor isolation verified - no cross-vendor leakage")
        return True
    except Exception as e:
        print(f"[FAIL] Test failed: {e}")
        return False


if __name__ == "__main__":
    print("=" * 60)
    print("PHASE 1 TEST SUITE")
    print("=" * 60)
    
    tests = [
        test_health,
        test_vendor_isolation_missing,
        test_index_text,
        test_index_image,
        test_search_text,
        test_search_image,
        test_rag_context,
        test_vendor_isolation,
    ]
    
    results = []
    for test in tests:
        try:
            result = test()
            results.append(result)
        except Exception as e:
            print(f"\n[ERROR] Test {test.__name__} crashed: {e}")
            import traceback
            traceback.print_exc()
            results.append(False)
    
    print("\n" + "=" * 60)
    passed = sum(results)
    total = len(results)
    print(f"RESULTS: {passed}/{total} tests passed")
    print("=" * 60)
    
    if passed == total:
        print("\n[SUCCESS] ALL TESTS PASSED!")
        print("Phase 1 is complete and working correctly!")
        print("Ready for Phase 2: Hugging Face embeddings integration")
        sys.exit(0)
    else:
        print(f"\n[PARTIAL] {total - passed} test(s) failed")
        sys.exit(1)


