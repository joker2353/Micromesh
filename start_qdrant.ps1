# Start Qdrant for Phase 3
# Runs Qdrant in Docker

Write-Host "=" * 60
Write-Host "Starting Qdrant Vector Database"
Write-Host "=" * 60
Write-Host ""
Write-Host "Qdrant will be available at: http://localhost:6333"
Write-Host "API endpoint: http://localhost:6333/dashboard"
Write-Host ""
Write-Host "Leave this running while using MicroMesh Phase 3"
Write-Host ""

docker run -p 6333:6333 -p 6334:6334 qdrant/qdrant

