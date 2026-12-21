# Release Review — AgTech Catalog

Candidates are staged for final human review; not yet published.

## `README.md`
- SHA-256: `ca5e5980a3242a991e9a9d083de614206c9a76d78494e98860efb1726264844a`
- Lines: 212
- H1 count: 1
- Changes: Clarified CORS troubleshooting scope

## `API_REFERENCE.md`
- SHA-256: `58dfd84b885718a47abac3494efb4442632f231562670f3438fc756aea89ce78`
- Lines: 137
- H1 count: 1
- Changes: No targeted correction required

## `ARCHITECTURE.md`
- SHA-256: `befdb12fde7a84c6ca3134cc2dd27b42775aaa8cf2c6e0991f406d961158e690`
- Lines: 288
- H1 count: 1
- Changes: Replaced historical frontend URL instruction

## `DEPLOYMENT.md`
- SHA-256: `bcc77857545cf5386b27860f92a6df1ae496a1f3ce9a0009fb57018323333212`
- Lines: 219
- H1 count: 1
- Changes: Added operational-status qualification: 🔄 Backup & Recovery; Qualified unverified backup automation heading; Added operational-status qualification: 🆘 Troubleshooting; Added operational-status qualification: 📈 Monitoring; Added operational-status qualification: 1. Application Monitoring; Added operational-status qualification: 3. Uptime Monitoring; Added operational-status qualification: 📅 Maintenance Schedule

## Configuration evidence to review

### Frontend API URL
- `index.html:239`: `const API_URL = "/api";`
- `index.html:345`: `const response = await fetch(`${API_URL}/categories`, { headers: { Accept: "application/json" } });`
- `index.html:365`: `const response = await fetch(`${API_URL}/entities?${params}`, { headers: { Accept: "application/json" } });`

### Nginx API routing
- `nginx.conf:53`: `location /api/ {`
- `nginx.conf:54`: `proxy_pass http://api:8000;`
- `nginx.conf:64`: `proxy_pass http://api:8000/health;`
- `nginx.conf:70`: `proxy_pass http://api:8000;`
- `nginx.conf:75`: `proxy_pass http://api:8000;`
- `nginx.conf:80`: `proxy_pass http://api:8000;`

### Compose published ports and environment-variable names
- `docker-compose.yml:7`: `POSTGRES_PASSWORD: ${POSTGRES_PASSWORD:?Set POSTGRES_PASSWORD in the deployment environment}`
- `docker-compose.yml:22`: `DATABASE_URL: postgresql://agtech:${POSTGRES_PASSWORD}@db:5432/agtech_platform`
- `docker-compose.yml:23`: `ADMIN_API_TOKEN: ${ADMIN_API_TOKEN:?Set ADMIN_API_TOKEN in the deployment environment}`
- `docker-compose.yml:24`: `CORS_ORIGINS: ${CORS_ORIGINS:-}`
- `docker-compose.yml:36`: `ports:`
- `docker-compose.yml:37`: `- "${WEB_BIND_ADDRESS:-127.0.0.1}:8080:80"`

## Remaining targeted findings

### old frontend port 3000: 0
- None found.

### obsolete secret variable: 0
- None found.

### obsolete no-auth statement: 0
- None found.

### unsupported filters DELETE route: 0
- None found.

### unqualified production-ready claim: 0
- None found.

### historical API line reference: 0
- None found.

## Limits

- Static review only; no runtime or browser verification performed.
- Candidate files are not yet approved for publication.
- Existing project documentation and code were not modified.
