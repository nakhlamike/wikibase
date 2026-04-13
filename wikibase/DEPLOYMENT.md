# WikiBase — SaaS Deployment Guide

How to take this from your personal Mac setup to a multi-tenant SaaS on a VPS serving 50+ companies.

## What You're Deploying

```
Your VPS
├── Postgres (pgvector)     — stores all wiki pages, users, jobs
├── Redis                   — job queue for async document ingestion
├── MinIO (S3-compatible)   — stores uploaded documents
├── WikiBase API            — FastAPI server (REST API)
├── WikiBase Worker         — Celery worker (processes documents)
└── (optional) Flower       — job monitoring dashboard
```

Each company gets:
- Their own tenant (isolated data via tenant_id on every row)
- Their own API key
- Their own wiki, documents, and query history
- Usage/cost tracking

## Step 1: Get a VPS

Any Linux VPS with Docker support. Recommended:
- **DigitalOcean**: $24/mo (4GB RAM, 2 vCPU) — handles 50 companies easily
- **Hetzner**: $10/mo (4GB RAM, 2 vCPU) — cheapest good option
- **AWS Lightsail**: $20/mo
- **Railway**: $20/mo (managed, easiest setup)

Minimum specs for 50 companies: **4GB RAM, 2 vCPU, 40GB SSD**

## Step 2: Clone the Repo to Your VPS

```bash
ssh root@your-vps-ip

# Install Docker + Docker Compose
curl -fsSL https://get.docker.com | sh

# Clone your code (or scp the wikibase/ directory)
mkdir -p /opt/wikibase
# From your Mac:
# scp -r /Volumes/Lexar\ SSD/Knowledge\ Base\ LLM/wikibase/ root@your-vps-ip:/opt/wikibase/
```

## Step 3: Configure Environment

```bash
cd /opt/wikibase
cp .env.example .env
nano .env
```

Set these values:

```bash
# IMPORTANT: For SaaS deployment, use API backend (not CLI)
# CLI only works on your Mac. VPS needs API keys.
WIKIBASE_LLM_BACKEND=api
WIKIBASE_ANTHROPIC_API_KEY=sk-ant-your-key-here

# Database (Docker Compose handles this, but set a strong password)
WIKIBASE_DATABASE_URL=postgresql://wikibase:CHANGE_THIS_PASSWORD@postgres:5432/wikibase

# Storage
WIKIBASE_STORAGE_BACKEND=s3
WIKIBASE_S3_BUCKET=wikibase-docs
WIKIBASE_S3_ENDPOINT_URL=http://minio:9000
WIKIBASE_S3_ACCESS_KEY=minioadmin
WIKIBASE_S3_SECRET_KEY=CHANGE_THIS_SECRET

# Redis
WIKIBASE_REDIS_URL=redis://redis:6379/0

# Models (Sonnet for ingest, Haiku for queries = best cost/quality ratio)
WIKIBASE_INGEST_MODEL=claude-sonnet-4-6
WIKIBASE_QUERY_MODEL_SIMPLE=claude-haiku-4-5-20251001
WIKIBASE_QUERY_MODEL_COMPLEX=claude-sonnet-4-6
```

## Step 4: Launch Everything

```bash
cd /opt/wikibase
docker-compose up -d
```

This starts all 5 services. Verify:

```bash
docker-compose ps          # All should be "Up"
curl http://localhost:8000/health   # Should return {"status": "ok"}
```

## Step 5: Run Database Migrations

```bash
docker-compose exec api alembic upgrade head
```

## Step 6: Create Your First Tenant (Company)

```bash
curl -X POST http://localhost:8000/api/tenants \
  -H "Content-Type: application/json" \
  -d '{"name": "Acme Corp", "slug": "acme"}'
```

Response includes the API key — **save it, shown only once**:
```json
{
  "data": {
    "id": "abc-123",
    "name": "Acme Corp",
    "slug": "acme",
    "api_key": "wb_live_xxxxxxxxxxxxxxxx"
  }
}
```

## Step 7: Point the Apps to Your VPS

In the WikiBase iOS/Mac app Settings, enter:
- **API Endpoint**: `https://your-domain.com` (or `http://your-vps-ip:8000`)
- **API Key**: The key from Step 6

## Step 8: Set Up HTTPS (Required for Production)

```bash
# Install Caddy (automatic HTTPS)
apt install -y caddy

# Edit Caddyfile
nano /etc/caddy/Caddyfile
```

```
wikibase.yourdomain.com {
    reverse_proxy localhost:8000
}
```

```bash
systemctl restart caddy
```

Now your API is at `https://wikibase.yourdomain.com` with automatic SSL.

## Step 9: Onboard Companies

For each new company:

```bash
# Create tenant
curl -X POST https://wikibase.yourdomain.com/api/tenants \
  -H "Content-Type: application/json" \
  -d '{"name": "Company Name", "slug": "company-slug"}'

# Give them their API key
# They enter it in the app Settings
```

## Managing 50+ Companies

### Monitor Usage

```bash
# Per-company costs
curl https://wikibase.yourdomain.com/api/costs \
  -H "Authorization: Bearer ADMIN_KEY"

# Per-company breakdown
curl https://wikibase.yourdomain.com/api/costs/breakdown \
  -H "Authorization: Bearer COMPANY_API_KEY"
```

### Monitor Jobs

```bash
# Flower dashboard (job monitoring)
open http://your-vps-ip:5555
```

### Scale When Needed

If 50 companies isn't enough:

```yaml
# docker-compose.yml — add more workers
worker-2:
  <<: *worker  # Same config as worker
  
worker-3:
  <<: *worker
```

Or move to separate servers:
- **API server**: handles requests
- **Worker server(s)**: process documents
- **DB server**: managed Postgres (DigitalOcean Managed DB, AWS RDS)

### Backup

```bash
# Database backup (run daily via cron)
docker-compose exec postgres pg_dump -U wikibase wikibase | gzip > /backups/wikibase-$(date +%Y%m%d).sql.gz

# Document storage backup
docker-compose exec minio mc mirror /data /backups/minio/
```

## Cost Breakdown at 50 Companies

| Item | Monthly Cost |
|------|-------------|
| VPS (4GB/2CPU) | $10-24 |
| Anthropic API (estimated) | $1,500-3,000 |
| Domain + SSL | Free (Caddy) |
| **Total** | **$1,510-3,024** |

**Revenue at $99/company**: $4,950/mo → **~60% margin**

## API Endpoints Reference

```
POST   /api/tenants                  Create company
GET    /api/tenants/me               Company info

POST   /api/documents/upload         Upload document
GET    /api/documents                List documents
GET    /api/documents/:id            Document status

GET    /api/pages                    Browse wiki
GET    /api/pages/:slug              Page content
GET    /api/pages/:slug/history      Version history

POST   /api/query                    Ask a question
GET    /api/query/history            Past queries

GET    /api/search?q=...             Search wiki
POST   /api/lint                     Health check

GET    /api/jobs/:id                 Job status
GET    /api/costs                    Usage stats
GET    /api/graph                    Knowledge graph
GET    /api/stats                    Dashboard stats
```

## Troubleshooting

**"Connection refused"** → `docker-compose ps` — check all services are up

**"API key invalid"** → Keys are hashed. If lost, create a new tenant.

**"Document stuck processing"** → Check worker logs: `docker-compose logs worker`

**Slow ingestion** → Normal. A 10-page doc takes 30-60s. It's calling Claude for each wiki page.

**Running out of memory** → Upgrade VPS or add swap: `fallocate -l 2G /swapfile && mkswap /swapfile && swapon /swapfile`
