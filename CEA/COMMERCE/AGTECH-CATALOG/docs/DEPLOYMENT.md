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
# AgTech Platform — Deployment Guide

## 🚀 Production Deployment

### Prerequisites
- Python 3.11+
- PostgreSQL 13+
- Docker (optional)
- Nginx (optional)
- 4GB+ RAM, 2+ CPU cores

---

## 📋 Pre-Deployment Checklist

### 1. Environment Configuration
```bash
# Copy and configure
cp backend/.env.example backend/.env

# Edit backend/.env
DATABASE_URL=postgresql://agtech_user:strong_password@localhost:5432/agtech_platform
CORS_ORIGINS=https://yourdomain.com,https://www.yourdomain.com
SQL_ECHO=False
ADMIN_SECRET_KEY=generate_random_key_here
```

### 2. Database Setup
```bash
# Create PostgreSQL database
sudo -u postgres createdb agtech_platform
sudo -u postgres createuser agtech_user
sudo -u postgres psql -c "ALTER USER agtech_user WITH PASSWORD 'strong_password'"
sudo -u postgres psql -c "GRANT ALL PRIVILEGES ON DATABASE agtech_platform TO agtech_user"

# Initialize schema
cd backend
python -c "from database import init_db; init_db()"

# Load sample data
python load_samples.py
```

### 3. Security Hardening
- [ ] Change all default passwords
- [ ] Enable SSL/TLS certificates (Let's Encrypt recommended)
- [ ] Set strong DATABASE_URL password
- [ ] Configure firewall rules
- [ ] Enable HTTPS only
- [ ] Set up rate limiting
- [ ] Add authentication/authorization

---

## 🐳 Docker Deployment (Recommended)

### 1. Build Images
```bash
# Build backend image
docker build -t agtech-api:1.0 ./backend

# Build frontend image (if custom)
docker build -t agtech-web:1.0 ./frontend
```

### 2. Run with Docker Compose
```bash
# Production mode
docker-compose -f docker-compose.yml up -d

# View logs
docker-compose logs -f api

# Stop services
docker-compose down
```

### 3. Database Backup
```bash
# Backup PostgreSQL
docker exec agtech_db pg_dump -U agtech agtech_platform > backup.sql

# Restore from backup
docker exec -i agtech_db psql -U agtech agtech_platform < backup.sql
```

---

## 🖥️ Manual Deployment (Linux/Ubuntu)

### 1. System Preparation
```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install dependencies
sudo apt install -y python3.11 python3.11-venv postgresql postgresql-contrib nginx

# Create app user
sudo useradd -m -s /bin/bash agtech
```

### 2. Backend Setup
```bash
# Clone/download project
cd /opt
sudo git clone <your-repo> agtech-platform
sudo chown -R agtech:agtech agtech-platform

# Setup as agtech user
sudo su - agtech
cd /opt/agtech-platform/backend

# Create virtual environment
python3.11 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Initialize database
python -c "from database import init_db; init_db()"
python load_samples.py

# Create systemd service
sudo tee /etc/systemd/system/agtech-api.service > /dev/null <<EOF
[Unit]
Description=AgTech Platform API
After=network.target postgresql.service
Requires=postgresql.service

[Service]
Type=notify
User=agtech
WorkingDirectory=/opt/agtech-platform/backend
ExecStart=/opt/agtech-platform/backend/venv/bin/uvicorn main:app --host 127.0.0.1 --port 8000
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF

# Enable and start service
sudo systemctl daemon-reload
sudo systemctl enable agtech-api
sudo systemctl start agtech-api
```

### 3. Nginx Configuration
```bash
# Create Nginx config
sudo tee /etc/nginx/sites-available/agtech > /dev/null <<'EOF'
upstream agtech_api {
    server 127.0.0.1:8000;
}

server {
    listen 80;
    server_name yourdomain.com www.yourdomain.com;
    
    # Redirect to HTTPS
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name yourdomain.com www.yourdomain.com;

    # SSL certificates (Let's Encrypt)
    ssl_certificate /etc/letsencrypt/live/yourdomain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/yourdomain.com/privkey.pem;

    # Security headers
    add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header X-XSS-Protection "1; mode=block" always;

    # Frontend
    location / {
        root /var/www/agtech;
        try_files $uri $uri/ /index.html;
        expires 1h;
    }

    # Admin panel
    location /admin {
        root /var/www/agtech;
        try_files $uri $uri/ /admin/index.html;
        expires 1h;
    }

    # API proxy
    location /api {
        proxy_pass http://agtech_api;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_read_timeout 30s;
    }

    # API docs
    location /docs {
        proxy_pass http://agtech_api;
        proxy_set_header Host $host;
    }

    # Gzip compression
    gzip on;
    gzip_types text/plain text/css application/json application/javascript;
    gzip_min_length 1000;
}
EOF

# Enable site
sudo ln -s /etc/nginx/sites-available/agtech /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

### 4. SSL Certificate (Let's Encrypt)
```bash
# Install certbot
sudo apt install -y certbot python3-certbot-nginx

# Generate certificate
sudo certbot certonly --nginx -d yourdomain.com -d www.yourdomain.com

# Auto-renewal (already enabled by default)
sudo systemctl status certbot.timer
```

### 5. Monitoring & Logs
```bash
# View API logs
sudo journalctl -u agtech-api -f

# Monitor system
sudo htop

# Database connections
psql -U agtech agtech_platform -c "SELECT count(*) as active_connections FROM pg_stat_activity;"
```

---

## 🚨 Production Security Checklist

- [ ] SSL/TLS enabled (HTTPS only)
- [ ] Firewall configured (port 80, 443 only)
- [ ] Strong passwords for all services
- [ ] Database backups automated
- [ ] Monitoring & alerting configured
- [ ] Rate limiting enabled
- [ ] CORS restricted to allowed domains
- [ ] SQL injection prevention (ORM used ✓)
- [ ] XSS protection headers set ✓
- [ ] CSRF protection (if needed)
- [ ] Authentication layer implemented
- [ ] Regular security updates
- [ ] Database connections pooled
- [ ] API response timeouts set
- [ ] Error logging (not to client)

---

## 📊 Performance Optimization

### 1. Database
```sql
-- Add indexes for common queries
CREATE INDEX idx_entity_type ON entity(type);
CREATE INDEX idx_entity_school ON entity(school);
CREATE INDEX idx_entity_rarity ON entity(rarity);
CREATE INDEX idx_entity_status ON entity(status);
CREATE INDEX idx_entity_name ON entity(name);

-- Analyze query plans
EXPLAIN ANALYZE SELECT * FROM entity WHERE school='Skunk' LIMIT 50;
```

### 2. Caching
```python
# Add Redis caching (optional)
from redis import Redis
redis_client = Redis(host='localhost', port=6379)

# Cache filter configs (rarely change)
@app.get("/api/filters", response_model=List[FilterConfigResponse])
async def list_filters(db: Session = Depends(get_db)):
    cached = redis_client.get("filters_all")
    if cached:
        return json.loads(cached)
    
    filters = db.query(FilterConfig).all()
    redis_client.setex("filters_all", 3600, json.dumps(filters))
    return filters
```

### 3. Database Connection Pooling
```python
# In database.py
from sqlalchemy.pool import QueuePool

engine = create_engine(
    DATABASE_URL,
    poolclass=QueuePool,
    pool_size=20,
    max_overflow=40,
    pool_recycle=3600,
    pool_pre_ping=True
)
```

### 4. API Rate Limiting
```python
# Install slowapi
pip install slowapi

from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter

@app.get("/api/entities")
@limiter.limit("100/minute")
async def list_entities(request: Request, ...):
    ...
```

---

## 📈 Monitoring

### 1. Application Monitoring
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
```bash
# Use external service like:
# - Pingdom
# - UptimeRobot
# - Healthchecks.io

# Health endpoint already available at:
# GET /health → {"status": "healthy", "version": "1.0.0"}
```

---

## 🆘 Troubleshooting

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

## 📅 Maintenance Schedule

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

## 🔄 Backup & Recovery

### Automated Backups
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

## 📞 Support & Contact

- **Documentation:** See `docs/` folder
- **API Docs:** https://yourdomain.com/docs
- **Issues:** Check logs at `/var/log/agtech/`

---

**Last Updated:** May 8, 2026
**Version:** 1.0.0

🚀 Your AgTech platform is ready for production!
