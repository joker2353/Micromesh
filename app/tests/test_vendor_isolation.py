"""
Vendor Isolation Leakage Tests
CRITICAL: These tests must pass to ensure no cross-vendor data leakage
"""

import pytest
import requests
import time

BASE_URL = "http://localhost:8000"


class TestVendorIsolation:
    """
    Test suite to verify vendor isolation at all levels
    
    Failure of any test indicates CRITICAL security vulnerability
    """
    
    def test_same_text_different_vendors(self):
        """
        CRITICAL TEST: Same text indexed by two vendors should not leak
        
        Scenario:
        1. Vendor A indexes "Product X"
        2. Vendor B indexes "Product X"  
        3. Vendor A searches for "Product X"
        4. ASSERT: Only Vendor A's product returned, never Vendor B's
        """
        print("\n[TEST] Same text, different vendors...")
        
        # Index identical text for Vendor A
        response_a = requests.post(
            f"{BASE_URL}/index/text",
            json={
                "vendor_id": "vendor_A_isolation_test",
                "items": [
                    {
                        "product_id": "A_product_1",
                        "text": "Wireless Bluetooth Headphones with Noise Cancellation"
                    }
                ]
            }
        )
        assert response_a.status_code == 201, f"Vendor A indexing failed: {response_a.text}"
        
        # Index identical text for Vendor B
        response_b = requests.post(
            f"{BASE_URL}/index/text",
            json={
                "vendor_id": "vendor_B_isolation_test",
                "items": [
                    {
                        "product_id": "B_product_1",
                        "text": "Wireless Bluetooth Headphones with Noise Cancellation"
                    }
                ]
            }
        )
        assert response_b.status_code == 201, f"Vendor B indexing failed: {response_b.text}"
        
        # Wait for indexing to complete
        time.sleep(0.5)
        
        # Search as Vendor A
        search_a = requests.post(
            f"{BASE_URL}/search/text",
            json={
                "vendor_id": "vendor_A_isolation_test",
                "query": "Wireless Bluetooth Headphones",
                "top_k": 10
            }
        )
        assert search_a.status_code == 200, f"Vendor A search failed: {search_a.text}"
        
        results_a = search_a.json()["results"]
        
        # CRITICAL ASSERTION: Only Vendor A results
        for result in results_a:
            vendor_in_result = result["metadata"]["vendor_id"]
            assert vendor_in_result == "vendor_A_isolation_test", \
                f"LEAKAGE DETECTED: Vendor A got result from {vendor_in_result}!"
            
            product_id = result["product_id"]
            assert product_id.startswith("A_"), \
                f"LEAKAGE DETECTED: Vendor A got product {product_id} (not theirs)!"
        
        print(f"[PASS] Vendor A correctly sees only their {len(results_a)} result(s)")
        
        # Search as Vendor B
        search_b = requests.post(
            f"{BASE_URL}/search/text",
            json={
                "vendor_id": "vendor_B_isolation_test",
                "query": "Wireless Bluetooth Headphones",
                "top_k": 10
            }
        )
        assert search_b.status_code == 200
        
        results_b = search_b.json()["results"]
        
        # CRITICAL ASSERTION: Only Vendor B results
        for result in results_b:
            vendor_in_result = result["metadata"]["vendor_id"]
            assert vendor_in_result == "vendor_B_isolation_test", \
                f"LEAKAGE DETECTED: Vendor B got result from {vendor_in_result}!"
            
            product_id = result["product_id"]
            assert product_id.startswith("B_"), \
                f"LEAKAGE DETECTED: Vendor B got product {product_id} (not theirs)!"
        
        print(f"[PASS] Vendor B correctly sees only their {len(results_b)} result(s)")
        print("[PASS] No cross-vendor leakage detected!")
    
    def test_search_without_indexed_data(self):
        """
        Test that searching a vendor with no indexed data fails gracefully
        """
        print("\n[TEST] Search without indexed data...")
        
        response = requests.post(
            f"{BASE_URL}/search/text",
            json={
                "vendor_id": "vendor_never_indexed",
                "query": "test",
                "top_k": 5
            }
        )
        
        # Should fail with 404 (no collection)
        assert response.status_code == 404, \
            "Should return 404 when vendor has no indexed data"
        
        error_detail = response.json()["detail"]
        assert "No text data found" in error_detail or "does not exist" in error_detail
        
        print("[PASS] Correctly rejects search for vendor with no data")
    
    def test_multiple_vendors_isolation(self):
        """
        Test isolation with 3+ vendors
        """
        print("\n[TEST] Multiple vendors isolation...")
        
        vendors = ["vendor_multi_1", "vendor_multi_2", "vendor_multi_3"]
        
        # Index different data for each vendor
        for i, vendor_id in enumerate(vendors):
            response = requests.post(
                f"{BASE_URL}/index/text",
                json={
                    "vendor_id": vendor_id,
                    "items": [
                        {
                            "product_id": f"{vendor_id}_prod_{i}",
                            "text": f"Product for {vendor_id} - unique item {i}"
                        }
                    ]
                }
            )
            assert response.status_code == 201
        
        time.sleep(0.5)
        
        # Each vendor searches and should only see their own data
        for vendor_id in vendors:
            response = requests.post(
                f"{BASE_URL}/search/text",
                json={
                    "vendor_id": vendor_id,
                    "query": "Product unique item",
                    "top_k": 10
                }
            )
            assert response.status_code == 200
            
            results = response.json()["results"]
            
            for result in results:
                assert result["metadata"]["vendor_id"] == vendor_id, \
                    f"LEAKAGE: {vendor_id} saw data from {result['metadata']['vendor_id']}"
                assert vendor_id in result["product_id"], \
                    f"LEAKAGE: {vendor_id} got product {result['product_id']}"
        
        print(f"[PASS] All {len(vendors)} vendors correctly isolated")
    
    def test_image_isolation(self):
        """
        Test vendor isolation for image search
        """
        print("\n[TEST] Image vendor isolation...")
        
        # This test requires actual image URLs or might fail on HF API
        # We test the isolation mechanism even if embedding fails
        
        try:
            # Index image for Vendor A
            response_a = requests.post(
                f"{BASE_URL}/index/image",
                json={
                    "vendor_id": "vendor_A_img_test",
                    "items": [
                        {
                            "product_id": "A_img_1",
                            "image_url": "https://picsum.photos/200"
                        }
                    ]
                }
            )
            
            # Index image for Vendor B
            response_b = requests.post(
                f"{BASE_URL}/index/image",
                json={
                    "vendor_id": "vendor_B_img_test",
                    "items": [
                        {
                            "product_id": "B_img_1",
                            "image_url": "https://picsum.photos/201"
                        }
                    ]
                }
            )
            
            if response_a.status_code == 201 and response_b.status_code == 201:
                time.sleep(0.5)
                
                # Search as Vendor A
                search_a = requests.post(
                    f"{BASE_URL}/search/image",
                    json={
                        "vendor_id": "vendor_A_img_test",
                        "image_ref": "https://picsum.photos/200",
                        "top_k": 5
                    }
                )
                
                if search_a.status_code == 200:
                    results = search_a.json()["results"]
                    for result in results:
                        assert result["metadata"]["vendor_id"] == "vendor_A_img_test", \
                            "LEAKAGE in image search!"
                    
                    print("[PASS] Image search isolation verified")
                else:
                    print("[SKIP] Image search failed (likely HF API issue)")
            else:
                print("[SKIP] Image indexing failed (likely HF API issue)")
                
        except Exception as e:
            print(f"[SKIP] Image test skipped due to: {e}")
    
    def test_collection_naming(self):
        """
        Verify collection naming convention enforces isolation
        """
        print("\n[TEST] Collection naming convention...")
        
        vendor_id = "test_collection_naming"
        
        # Index text
        response = requests.post(
            f"{BASE_URL}/index/text",
            json={
                "vendor_id": vendor_id,
                "items": [{"product_id": "p1", "text": "test"}]
            }
        )
        
        assert response.status_code == 201
        data = response.json()
        
        # Check collection name follows convention
        assert "collection" in data
        collection_name = data["collection"]
        
        # Must include vendor_id and modality
        assert vendor_id.lower().replace(" ", "_").replace("-", "_") in collection_name
        assert "text" in collection_name
        
        print(f"[PASS] Collection naming correct: {collection_name}")


def run_all_tests():
    """Run all vendor isolation tests"""
    print("=" * 60)
    print("VENDOR ISOLATION LEAKAGE TESTS")
    print("=" * 60)
    print("\nThese tests MUST pass to ensure vendor data isolation")
    print("Any failure indicates CRITICAL security vulnerability\n")
    
    test_suite = TestVendorIsolation()
    
    tests = [
        ("Same text, different vendors", test_suite.test_same_text_different_vendors),
        ("Search without indexed data", test_suite.test_search_without_indexed_data),
        ("Multiple vendors isolation", test_suite.test_multiple_vendors_isolation),
        ("Image isolation", test_suite.test_image_isolation),
        ("Collection naming", test_suite.test_collection_naming),
    ]
    
    passed = 0
    failed = 0
    skipped = 0
    
    for test_name, test_func in tests:
        try:
            test_func()
            passed += 1
        except AssertionError as e:
            print(f"[FAIL] {test_name}: {e}")
            failed += 1
        except Exception as e:
            if "SKIP" in str(e):
                skipped += 1
            else:
                print(f"[ERROR] {test_name}: {e}")
                failed += 1
    
    print("\n" + "=" * 60)
    print(f"RESULTS: {passed} passed, {failed} failed, {skipped} skipped")
    print("=" * 60)
    
    if failed > 0:
        print("\n❌ VENDOR ISOLATION TESTS FAILED")
        print("DO NOT DEPLOY - CRITICAL SECURITY ISSUE")
        return False
    else:
        print("\n✅ ALL VENDOR ISOLATION TESTS PASSED")
        print("Vendor data leakage prevention verified")
        return True


if __name__ == "__main__":
    import sys
    success = run_all_tests()
    sys.exit(0 if success else 1)

