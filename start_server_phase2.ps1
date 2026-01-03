# Start MicroMesh Server - Phase 2
# Sets HF_API_TOKEN and starts uvicorn

$env:HF_API_TOKEN = "YOUR_TOKEN_HERE"

Write-Host "=" * 60
Write-Host "Starting MicroMesh Server - Phase 2"
Write-Host "=" * 60
Write-Host "HF_API_TOKEN: $($env:HF_API_TOKEN.Substring(0, 15))..."
Write-Host ""

cd D:\MicroMesh
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000


