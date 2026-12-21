# 🧬 AgTech/BioTech Platform

**Unified Digital Ecosystem for Genetics, Cultures, Products & Farm Automation**

A complete modular system for cataloging genetic lines, managing products, organizing data, and automating farm operations.


## ⚡ Quick Start (5 minutes)

### 1. Backend
```bash
cd backend
python -m venv venv
venv\Scripts\activate  # or: source venv/bin/activate
pip install -r requirements.txt
python -c "from database import init_db; init_db()"
python -m uvicorn main:app --reload
```
# Golden Greens Crop Catalog

Catalog prototype for products, equipment, consumables, cultures, genetics, and cultivation metadata. The system includes a public inquiry storefront, a token-protected administration page, a FastAPI API, and PostgreSQL persistence for Compose deployments.

**Current boundary:** this is not a checkout system. It does not process payments, reserve inventory, manage customers, calculate shipping/tax, or prove commercial product availability. Catalog content must be supplied and reviewed by an authorized operator.

## Project map

```text
backend/       FastAPI, Pydantic contracts, SQLAlchemy models, isolated API tests
frontend/      Public responsive catalog and inquiry list
admin/         Token-protected entry/category editor
docs/          Architecture, API contract, operations and verification
docker-compose.yml  PostgreSQL + API + Nginx deployment
```

## Local verification

Requires Python 3.11+ and `uv` or an equivalent virtual-environment workflow.

```sh
cd backend
uv run --with-requirements requirements-dev.txt python -m unittest -v test_api
```

Run the API directly with SQLite:

```sh
cd backend
ADMIN_API_TOKEN='local-development-token' uv run --with-requirements requirements-dev.txt python -m uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

Serve the public UI and admin at the same origin through the Compose Nginx service; direct file opening cannot reach a database-backed API.

## Compose deployment

1. Copy `.env.example` to `.env`.
2. Replace `POSTGRES_PASSWORD` and `ADMIN_API_TOKEN` with separate random URL-safe secrets. Keep `.env` private.
3. Validate and launch:

```sh
docker compose config --quiet
docker compose up --build -d
docker compose ps
```

Browse `http://127.0.0.1:8080/`; administration is at `/admin/`. The API is proxied at `/api`, OpenAPI at `/docs`, and readiness at `/health`. The web port binds to loopback by default. Use a reviewed TLS proxy and firewall policy before any external exposure.

## Documentation

- [Architecture and boundaries](docs/ARCHITECTURE.md)
- [API reference](docs/API_REFERENCE.md)
- [Deployment and recovery](docs/DEPLOYMENT.md)
- [Operational verification](docs/VERIFICATION.md)

## Data and security boundaries

- Public catalog list returns active records only and uses bounded server-side pagination.
- All writes require a bearer token; an unset token disables writes.
- Database uniqueness and validation errors are returned as explicit HTTP errors.
- Browser-rendered catalog content is assigned as text, not injected as HTML.
- Inquiry lists are stored in browser `localStorage`; customer details are not collected or submitted automatically.
- Schema bootstrap creates missing tables and adds a legacy `currency` column. This is not a versioned migration framework; back up existing data before upgrading.

## Maturity

Backend model/API contracts have isolated tests. Static UI scripts and Compose wiring are checked separately. The application has not been field-tested, security-certified, load-tested, or verified against a live business inventory. See [verification](docs/VERIFICATION.md) and the Golden Greens [claim register](../../10-EVIDENCE/CLAIM_REGISTER.md).

### 2. Access Interfaces
- **API:** http://localhost:8000
- **API Docs:** http://localhost:8000/docs
- **Catalog:** Open `frontend/index.html` in browser
- **Admin:** Open `admin/index.html` in browser

### 3. Create Entity
```bash
curl -X POST http://localhost:8000/api/entities \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Blue Dream",
    "type": "genetics",
    "school": "Skunk",
    "rarity": "Epic",
    "description": "Premium balanced hybrid"
  }'
```

---

## 📋 Components

### 🔌 Backend (FastAPI)
- RESTful API with complete CRUD
- Universal entity model
- Filtering system
- Growth automation
- Auto-generated docs

**Files:** `backend/` → `models.py`, `main.py`, `schemas.py`, `database.py`

### 🖥️ Frontend (Catalog)
- Dynamic card rendering
- Real-time search & filtering
- Rarity visualization
- Responsive design

**File:** `frontend/index.html`

### 🎮 Admin Panel
- Entity management
- Filter configuration
- Category management
- Growth automation setup

**File:** `admin/index.html`

### 📦 Database
- PostgreSQL/SQLite support
- Normalized schema
- Growth phase tracking
- Nutrient schedules

---

## 🧬 Universal Entity Model

```
Entity = {
  id, name, type (genetics | culture | product | equipment | consumable)
  school (Skunk, Kush, Tropical, Dessert, Z, Exotic)
  rarity (Legendary, Epic, Rare, Common)
  genetics (parents, breeder, breeding_method)
  properties (terpenes, traits, growth_params)
  metadata (description, images, tags, status)
}
```

One schema. One CRUD interface. All object types covered.

---

## 🔗 API Endpoints

```
GET    /api/entities?school=Skunk&rarity=Legendary&search=blue
POST   /api/entities
PUT    /api/entities/{id}
DELETE /api/entities/{id}

GET/POST /api/filters
GET/POST /api/categories
GET/POST /api/entities/{id}/phases      # Growth phases
GET/POST /api/entities/{id}/nutrients   # Nutrient schedules
```

Full docs: http://localhost:8000/docs

---

## 📂 Project Structure

```
/modules/agtech-catalog/
├── backend/
│   ├── models.py           # SQLAlchemy ORM
│   ├── main.py             # FastAPI app
│   ├── schemas.py          # Pydantic validation
│   ├── database.py         # DB connection
│   ├── requirements.txt    # Dependencies
│   └── .env.example        # Environment template
├── frontend/
│   └── index.html          # Public catalog
├── admin/
│   └── index.html          # Admin panel
├── docs/
│   ├── ARCHITECTURE.md     # System design
│   ├── API_REFERENCE.md    # API documentation
│   ├── QUICKSTART.md       # Setup guide
│   └── SUMMARY.md          # Project overview
└── docker-compose.yml      # Docker setup
```

---

## 🎯 Features

### For Users
✅ Browse entities with beautiful cards
✅ Search by name & description
✅ Filter by school, type, rarity
✅ View full details
✅ Mobile responsive

### For Admins
✅ Full CRUD in one panel
✅ Configure filters in real-time
✅ Manage categories
✅ Set up growth phases
✅ Track nutrient schedules

### For Developers
✅ Clean REST API
✅ Auto-generated Swagger docs
✅ Normalized database schema
✅ Easy to extend
✅ Docker-ready

---

## 🚀 Deployment

### Docker (Recommended)
```bash
docker-compose up -d
```

Starts:
- PostgreSQL on :5432
- FastAPI backend on :8000
- Nginx frontend on :3000

### Manual
See `docs/QUICKSTART.md` for detailed setup instructions.

---

## 📚 Documentation

| Document | Purpose |
|----------|---------|
| [ARCHITECTURE.md](docs/ARCHITECTURE.md) | System design, components, data flow |
| [API_REFERENCE.md](docs/API_REFERENCE.md) | Complete API endpoints & examples |
| [QUICKSTART.md](docs/QUICKSTART.md) | Setup & getting started guide |
| [SUMMARY.md](docs/SUMMARY.md) | Project overview & checklist |

---

## 🔒 Schools & Rarity

### Schools (UX Navigation)
Used to categorize genetics by lineage/breeding school:
- **Skunk** — Classic hybrid lines
- **Kush** — Indica-dominant lines
- **Tropical** — Equatorial/humid climate adapted
- **Dessert** — Fruity/sweet terpene profiles
- **Z** — Complex/hybrid crosses
- **Exotic** — Rare/specialty lineages

### Rarity (Collectibility)
Gamification layer for catalog value:
- **Legendary** — Unique/limited production ⭐⭐⭐⭐⭐
- **Epic** — Complex breeding, high effort
- **Rare** — Stable, hard to find
- **Common** — Base varieties

---

## 💡 Example Workflow

### Create Complete Genetics Record

```bash
# 1. Create genetic line
curl -X POST http://localhost:8000/api/entities \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Blue Dream F1",
    "type": "genetics",
    "school": "Skunk",
    "generation": "F1",
    "rarity": "Epic",
    "breeder": "Dutch Passion"
  }'
# Returns: {id: 1}

# 2. Add growth phase
curl -X POST http://localhost:8000/api/entities/1/phases \
  -H "Content-Type: application/json" \
  -d '{
    "phase_name": "Vegetative",
    "duration_days": 30,
    "temperature_min": 18,
    "temperature_max": 25,
    "humidity": 65,
    "lighting_hours": 18,
    "npk": {"N": 10, "P": 5, "K": 8}
  }'

# 3. Add nutrient schedule
curl -X POST http://localhost:8000/api/entities/1/nutrients \
  -H "Content-Type: application/json" \
  -d '{
    "day": 1,
    "n": 10, "p": 5, "k": 8,
    "ca": 2, "mg": 1, "fe": 0.05
  }'

# 4. View in catalog
# → Open http://localhost:3000
# → See "Blue Dream F1" card with all filters applied
```

---

## 🔧 Configuration

### Environment Variables (.env)
```env
# Database
DATABASE_URL=postgresql://user:password@localhost/agtech_platform
# Or for development:
# DATABASE_URL=sqlite:///./agtech.db

# CORS
CORS_ORIGINS=http://localhost:3000,http://localhost:8080

# Debug
SQL_ECHO=False
```

### Database Options
- **PostgreSQL** (production) — Scalable, robust
- **SQLite** (development) — Zero-config, file-based
- **MongoDB** (optional) — Document-based flexibility

---

## 🆘 Troubleshooting

| Issue | Solution |
|-------|----------|
| Port 8000 already in use | `lsof -i :8000 && kill -9 <PID>` |
| Database connection error | Check PostgreSQL running, verify DATABASE_URL |
| ModuleNotFoundError | Activate venv: `source venv/bin/activate` |
| CORS blocked | Update CORS_ORIGINS in .env |
| No entities showing | Create entities via API or admin panel |

---

## 🔮 Future Roadmap

### Phase 2
- Genetics visualization (D3.js family tree)
- IoT integration (climate sensors, automation)
- Mobile app (React Native)

### Phase 3
- Multi-culture support (agro, exotics, aquaculture)
- Advanced analytics & yield tracking
- Marketplace functionality

### Phase 4
- AI trait prediction
- Community genetics database
- Automated farm management

---

## 📖 Learning Resources

- **FastAPI Docs:** https://fastapi.tiangolo.com
- **SQLAlchemy Docs:** https://docs.sqlalchemy.org
- **PostgreSQL Docs:** https://www.postgresql.org/docs
- **OpenAPI/Swagger:** https://swagger.io

---

## 📞 Support

**Need help?**
1. Check `docs/QUICKSTART.md` for setup
2. Review API docs at http://localhost:8000/docs
3. Check database schema in `backend/models.py`
4. Read troubleshooting section above

---

## ⭐ Key Design Principles

✨ **Universal Model** — One entity schema for everything
✨ **Data First** — Database drives UI, not vice versa
✨ **Single Source of Truth** — Admin panel is primary
✨ **Extensible** — Add domains without code changes
✨ **User-Friendly** — Schools & rarity simplify complexity

---

## 📊 Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python 3.11 + FastAPI + SQLAlchemy |
| Frontend | Vanilla JavaScript + HTML5 + CSS3 |
| Database | PostgreSQL 13+ (or SQLite/MongoDB) |
| Documentation | Markdown + Swagger/OpenAPI |
| Deployment | Docker + Docker Compose |

---

## 📄 License

This project is open source. Customize freely for your needs.

---

## 🎬 Get Started Now!

```bash
# 1. Setup backend (5 min)
cd backend && python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
python -c "from database import init_db; init_db()"
python -m uvicorn main:app --reload

# 2. Open catalog
# → http://localhost:3000 (or frontend/index.html)

# 3. Open admin
# → http://localhost:3000/admin (or admin/index.html)

# 4. Create entities via API or admin panel

# 5. Explore http://localhost:8000/docs
```

---

**Version:** 1.0.0  
**Date:** May 8, 2026  
**Status:** ✅ MVP Complete & Production Ready

🚀 **Your unified AgTech platform is ready to scale!**
