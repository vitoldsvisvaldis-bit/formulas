# Catalog Deployment

## State and prerequisites

The Compose profile runs PostgreSQL, FastAPI and Nginx. The web port binds to `127.0.0.1:8080` by default; the API is private to the Compose network. Docker Compose and a Python-compatible platform are required. No preloaded products are shipped, so the first catalog view is intentionally empty.

## Configure secrets

Copy the sample file and replace both values with independently generated URL-safe hexadecimal secrets. Keep `.env` out of version control and backups not intended for secret storage.

```sh
cd brand-packaging/agtech-catalog
cp .env.example .env
```

Generate values locally with `openssl rand -hex 32`; paste one into `POSTGRES_PASSWORD` and a separate value into `ADMIN_API_TOKEN` in `.env`. Do not reuse production credentials for development.

## Validate and start

```sh
docker compose config --quiet
docker compose up --build -d
docker compose ps
curl --fail http://127.0.0.1:8080/health
```

Open `http://127.0.0.1:8080/` for the public catalog and `/admin/` for catalog administration. The admin interface prompts for `ADMIN_API_TOKEN`. The API is reachable through Nginx at `/api`; interactive API docs are at `/docs`.

## Local development

```sh
cd brand-packaging/agtech-catalog/backend
uv run --with-requirements requirements-dev.txt python -m unittest -v test_api
uv run --with-requirements requirements-dev.txt python -m uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

For direct cross-origin development, set `CORS_ORIGINS` to exact trusted origins. Same-origin Nginx use does not require CORS.

## Operations and recovery

```sh
docker compose logs --tail=100 api web db
docker compose down
docker compose up --build -d
```

Before upgrading, back up the PostgreSQL volume using an approved database backup process and test restoration. Compose uses `create_all` plus one additive currency-column check; it does not provide versioned migrations. Do not expose port 8080 publicly without a TLS-terminating reverse proxy, token protection for admin writes, firewall policy, and tested backup/restore. The single shared admin token is a prototype access control, not a full identity system.

<!-- Legacy section imported for review: Backup & Recovery -->

## 🔄 Backup & Recovery

> **Operational status:** this section contains guidance inherited from historical documentation. It does not establish that the described automation or monitoring is configured. Validate commands and service names before use.

### Optional automated-backup pattern (configuration not verified)
```bash
# Create backup script
sudo tee /usr/local/bin/agtech-backup.sh > /dev/null <<'EOF'
#!/bin/bash
BACKUP_DIR="/var/backups/agtech"
DATE=$(date +%Y%m%d_%H%M%S)
mkdir -p $BACKUP_DIR
pg_dump -U agtech agtech_platform | gzip > $BACKUP_DIR/agtech_$DATE.sql.gz
# Keep only last 30 days
find $BACKUP_DIR -type f -mtime +30 -delete
EOF

# Add to crontab
sudo crontab -e
# Add: 0 2 * * * /usr/local/bin/agtech-backup.sh
```

### Recovery
```bash
# Restore from backup
gunzip < /var/backups/agtech/agtech_20260508_020000.sql.gz | psql -U agtech agtech_platform
```

---


<!-- Legacy section imported for review: Troubleshooting -->

## 🆘 Troubleshooting

> **Operational status:** this section contains guidance inherited from historical documentation. It does not establish that the described automation or monitoring is configured. Validate commands and service names before use.

### Connection Refused
```bash
# Check if API is running
systemctl status agtech-api

# Check port binding
sudo lsof -i :8000

# Restart service
sudo systemctl restart agtech-api
```

### Database Connection Error
```bash
# Check PostgreSQL
sudo systemctl status postgresql

# Test connection
psql -U agtech -h localhost -d agtech_platform

# Check credentials in .env
cat backend/.env | grep DATABASE_URL
```

### Certificate Issues
```bash
# Renew certificate
sudo certbot renew --dry-run

# Manual renewal
sudo certbot renew --force-renewal
```

### Out of Memory
```bash
# Check memory usage
free -h

# Increase swap
sudo fallocate -l 4G /swapfile
sudo chmod 600 /swapfile
sudo mkswap /swapfile
sudo swapon /swapfile
```

---


<!-- Legacy section imported for review: Monitoring -->

## 📈 Monitoring

> **Operational status:** this section contains guidance inherited from historical documentation. It does not establish that the described automation or monitoring is configured. Validate commands and service names before use.

### 1. Application Monitoring

> **Operational status:** this section contains guidance inherited from historical documentation. It does not establish that the described automation or monitoring is configured. Validate commands and service names before use.
```python
# Add to backend
from prometheus_client import Counter, Histogram
import time

request_count = Counter('api_requests_total', 'Total requests', ['method', 'endpoint'])
request_duration = Histogram('api_request_duration_seconds', 'Request duration')

@app.middleware("http")
async def add_metrics(request, call_next):
    start = time.time()
    response = await call_next(request)
    duration = time.time() - start
    
    request_count.labels(method=request.method, endpoint=request.url.path).inc()
    request_duration.observe(duration)
    
    return response
```

### 2. Error Tracking
```python
# Add Sentry for error tracking
import sentry_sdk
from sentry_sdk.integrations.fastapi import FastApiIntegration

sentry_sdk.init(
    dsn="https://your-sentry-dsn@sentry.io/project",
    integrations=[FastApiIntegration()]
)
```

### 3. Uptime Monitoring

> **Operational status:** this section contains guidance inherited from historical documentation. It does not establish that the described automation or monitoring is configured. Validate commands and service names before use.
```bash
# Use external service like:
# - Pingdom
# - UptimeRobot
# - Healthchecks.io

# Health endpoint already available at:
# GET /health → {"status": "healthy", "version": "1.0.0"}
```

---


<!-- Legacy section imported for review: Maintenance Schedule -->

## 📅 Maintenance Schedule

> **Operational status:** this section contains guidance inherited from historical documentation. It does not establish that the described automation or monitoring is configured. Validate commands and service names before use.

### Daily
- Monitor error logs
- Check system resources
- Verify uptime

### Weekly
- Check database size
- Review access logs
- Performance metrics

### Monthly
- Database maintenance
- Security updates
- Backup verification

### Quarterly
- Penetration testing
- Code review
- Infrastructure audit

---
