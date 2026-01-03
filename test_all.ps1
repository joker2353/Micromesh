# MicroMesh Complete Test Script
# Tests all functionality end-to-end

Write-Host "=" * 60
Write-Host "MicroMesh Complete Testing Suite"
Write-Host "=" * 60

# Prerequisites check
Write-Host "`n[CHECK] Prerequisites..."
$python_version = python --version
Write-Host "Python: $python_version"

# Check if server is running
Write-Host "`n[CHECK] Testing server connection..."
try {
    $health = curl.exe http://localhost:8000/health 2>$null
    Write-Host "[OK] Server is running"
} catch {
    Write-Host "[ERROR] Server not running!"
    Write-Host "Start server first:"
    Write-Host '  $env:HF_API_TOKEN = "YOUR_TOKEN_HERE"'
    Write-Host "  uvicorn app.main:app --reload"
    exit 1
}

# Test 1: Health Check
Write-Host "`n[TEST 1] Health Check..."
$response = curl.exe http://localhost:8000/health
Write-Host $response
if ($response -like "*healthy*") {
    Write-Host "[PASS] Health check passed"
} else {
    Write-Host "[FAIL] Health check failed"
}

# Test 2: Text Indexing
Write-Host "`n[TEST 2] Text Indexing..."
$response = curl.exe -X POST http://localhost:8000/index/text `
  -H "Content-Type: application/json" `
  -d '{\"vendor_id\": \"test_vendor_auto\", \"items\": [{\"product_id\": \"p1\", \"text\": \"Wireless Bluetooth Headphones\"}, {\"product_id\": \"p2\", \"text\": \"USB-C Cable\"}]}'
Write-Host $response
if ($response -like "*embeddings_generated*") {
    Write-Host "[PASS] Text indexing passed"
} else {
    Write-Host "[FAIL] Text indexing failed"
}

Start-Sleep -Seconds 1

# Test 3: Text Search
Write-Host "`n[TEST 3] Text Search..."
$response = curl.exe -X POST http://localhost:8000/search/text `
  -H "Content-Type: application/json" `
  -d '{\"vendor_id\": \"test_vendor_auto\", \"query\": \"wireless\", \"top_k\": 5}'
Write-Host $response
if ($response -like "*score*") {
    Write-Host "[PASS] Text search passed"
} else {
    Write-Host "[FAIL] Text search failed"
}

# Test 4: RAG Context
Write-Host "`n[TEST 4] RAG Context..."
$response = curl.exe -X POST http://localhost:8000/rag/context `
  -H "Content-Type: application/json" `
  -d '{\"vendor_id\": \"test_vendor_auto\", \"query\": \"What products are available?\", \"top_k\": 3}'
Write-Host $response
if ($response -like "*formatted_context*") {
    Write-Host "[PASS] RAG context passed"
} else {
    Write-Host "[FAIL] RAG context failed"
}

# Test 5: Vendor Isolation Tests
Write-Host "`n[TEST 5] Vendor Isolation Tests..."
Write-Host "Running comprehensive isolation tests..."
$env:HF_API_TOKEN = "YOUR_TOKEN_HERE"
python app/tests/test_vendor_isolation.py

Write-Host "`n" + "=" * 60
Write-Host "Testing Complete!"
Write-Host "=" * 60
Write-Host "`nNext steps:"
Write-Host "1. Review results above"
Write-Host "2. Check http://localhost:8000/docs for interactive testing"
Write-Host "3. If all passed, test Docker deployment:"
Write-Host "   docker compose up --build"

