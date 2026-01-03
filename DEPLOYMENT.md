# MicroMesh Deployment Guide

## One-Command Deployment

### Prerequisites

1. **Docker** installed ([Get Docker](https://docs.docker.com/get-docker/))
2. **Docker Compose** installed (usually included with Docker Desktop)
3. **Hugging Face Token** ([Get free token](https://huggingface.co/settings/tokens))

### Quick Start

```bash
# 1. Clone repository
git clone <repository-url>
cd MicroMesh

# 2. Create .env file with your token
echo "HF_API_TOKEN=hf_your_token_here" > .env

# 3. Start everything
docker compose up --build
```

System will be available at:
- API: http://localhost:8000
- Docs: http://localhost:8000/docs
- Qdrant: http://localhost:6333

---

## Configuration

### Environment Variables

Create `.env` file (copy from `.env.example`):

```bash
# Required
HF_API_TOKEN=hf_your_token_here

# Optional (defaults work fine)
DEBUG=False
QDRANT_HOST=qdrant
QDRANT_PORT=6333
DEFAULT_TOP_K=10
MAX_TOP_K=100
```

### Custom Configuration

Edit `docker-compose.yml` to customize:
- Ports
- Resource limits
- Volume mounts
- Network settings

---

## Production Deployment

### Security Recommendations

1. **Never commit `.env` file** (in `.gitignore`)
2. **Use secrets management** (Docker secrets, Kubernetes secrets)
3. **Run as non-root** (already configured in Dockerfile)
4. **Enable HTTPS** (use reverse proxy like Nginx)
5. **Rate limiting** (use API gateway)

### Scaling Options

**Horizontal Scaling**:
```bash
docker compose up --scale retriever=3
```

**Resource Limits**:
```yaml
# In docker-compose.yml
services:
  retriever:
    deploy:
      resources:
        limits:
          cpus: '2'
          memory: 4G
```

**Load Balancing**:
```yaml
# Add Nginx service
nginx:
  image: nginx:alpine
  ports:
    - "80:80"
  volumes:
    - ./nginx.conf:/etc/nginx/nginx.conf
```

---

## Monitoring

### Health Checks

```bash
# System health
curl http://localhost:8000/health

# Container status
docker compose ps

# Logs
docker compose logs -f retriever
docker compose logs -f qdrant
```

### Metrics

```bash
# Qdrant metrics
curl http://localhost:6333/metrics

# Application logs
docker compose logs retriever | grep ERROR
```

---

## Backup & Recovery

### Backup Qdrant Data

```bash
# Stop services
docker compose down

# Backup volume
docker run --rm -v micromesh_qdrant_data:/data -v $(pwd):/backup \
  alpine tar czf /backup/qdrant-backup.tar.gz /data

# Restart
docker compose up -d
```

### Restore Qdrant Data

```bash
# Stop services
docker compose down

# Restore volume
docker run --rm -v micromesh_qdrant_data:/data -v $(pwd):/backup \
  alpine tar xzf /backup/qdrant-backup.tar.gz -C /

# Restart
docker compose up -d
```

---

## Troubleshooting

### Common Issues

**1. Port already in use**
```bash
# Change ports in docker-compose.yml
ports:
  - "8001:8000"  # Use different host port
```

**2. Qdrant connection fails**
```bash
# Check Qdrant is healthy
docker compose ps qdrant

# View Qdrant logs
docker compose logs qdrant
```

**3. Out of memory**
```bash
# Increase Docker memory limit
# Docker Desktop → Settings → Resources → Memory
```

**4. Slow startup**
```bash
# Increase healthcheck timeout
# Edit docker-compose.yml healthcheck settings
```

---

## Updates

### Update System

```bash
# Pull latest code
git pull origin main

# Rebuild and restart
docker compose down
docker compose up --build
```

### Update Dependencies

```bash
# Edit requirements.txt
# Rebuild
docker compose build --no-cache retriever
docker compose up -d
```

---

## Cleanup

### Remove All Data

```bash
# Stop and remove containers, networks, volumes
docker compose down -v

# Remove images
docker rmi micromesh-retriever qdrant/qdrant
```

### Remove Only Containers

```bash
# Keep volumes (data persists)
docker compose down
```

---

## Cloud Deployment

### AWS ECS

```bash
# Use ecs-cli or Copilot
copilot init
copilot deploy
```

### Google Cloud Run

```bash
# Build and push
gcloud builds submit --tag gcr.io/PROJECT/micromesh
gcloud run deploy --image gcr.io/PROJECT/micromesh
```

### Azure Container Instances

```bash
# Deploy
az container create --resource-group myResourceGroup \
  --name micromesh --image micromesh:latest
```

---

## Support

For deployment issues:
1. Check logs: `docker compose logs`
2. Review health: `docker compose ps`
3. Test connectivity: `curl http://localhost:8000/health`
4. Open issue on GitHub

---

**Deployment should take < 5 minutes from start to running system!**

