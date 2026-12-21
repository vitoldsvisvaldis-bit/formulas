# 🧬 AgTech/BioTech Platform

**Unified Digital Ecosystem for Genetics, Cultures, Products & Farm Automation**

A complete modular system for cataloging genetic lines, managing products, organizing data, and automating farm operations.

---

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
