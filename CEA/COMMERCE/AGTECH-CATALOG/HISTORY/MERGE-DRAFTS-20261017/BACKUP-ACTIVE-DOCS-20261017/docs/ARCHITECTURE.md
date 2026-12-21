# Catalog Architecture

**Baseline:** catalog API v2, initial 2026-10-01.  
**State:** implemented prototype; deployment and real content remain environment-dependent.

## Structure

```text
Browser
  ├── public storefront (static HTML/CSS/JS)
  └── admin workspace (static HTML/CSS/JS + bearer token)
         │ same-origin /api
         ▼
       Nginx reverse proxy
         │ private compose network
         ▼
       FastAPI service
         │ SQLAlchemy session per request
         ▼
     PostgreSQL (deployment) / SQLite (development and tests)
```

The public interface is read-only. Administrative mutations require `Authorization: Bearer <ADMIN_API_TOKEN>`. A missing token configuration disables writes with HTTP 503; an invalid token receives HTTP 401. The token is stored in browser `sessionStorage` for the current tab session. Protect production traffic with TLS and keep the API off public host ports.

## Data model

- `Entity` is a typed catalog record: culture, genetics, product, equipment, or consumable.
- Parent relationships are many-to-many self-relations with self-parent rejection.
- Categories are many-to-many records with unique normalized slugs.
- Price is nullable `Numeric(12, 2)` with a separate ISO currency allowlist.
- Growth phase and nutrient schedule records belong to an entity and cascade on entity deletion.
- JSON fields hold descriptive attributes; core identity, type, price and stock remain typed columns.

## Data flow

1. Public filters become bounded query parameters.
2. API validates query and write bodies with Pydantic.
3. SQLAlchemy applies filters and deterministic ordering.
4. List responses return `items`, `total`, `skip`, and `limit`.
5. Browser creates DOM nodes and assigns remote text with `textContent`; no catalog strings are interpolated as HTML.
6. Inquiry selections remain in the user's browser and become an email draft. No payment, order, inventory reservation, or customer database is implemented.

## State and authority

- Public reads expose active entries only; admin can set `planned`, `active`, or `archived`.
- Database owns persisted catalog state.
- UI filters, current page, and inquiry selection are browser-local state.
- Admin token is an infrastructure secret, not an entity field.
- The catalog does not issue physical control commands.

## Failure and recovery

- `/health` performs a database query and returns 503 if persistence is unavailable.
- Uniqueness conflicts return 409; missing entity returns 404; request validation returns 422.
- Writes commit transactionally; failed integrity commits roll back.
- PostgreSQL data is stored in a named volume. Back it up before image or schema changes.
- `create_all` creates missing tables; the only explicit legacy-column migration currently adds `entity.currency`. It is not a general migration framework. Existing databases require a tested backup and migration plan before future destructive or type-changing schema updates.

## Explicit non-goals in this baseline

- No payment checkout, customer accounts, tax/shipping calculation, reservations, or order fulfillment.
- No JWT, roles, token rotation, or admin user management; one shared deployment token gates writes.
- No MongoDB, Vue/React client, mobile app, full-text index, or IoT control integration.
- No production readiness, security certification, or uptime claim is made by this architecture document.
# AgTech/BioTech Platform — Complete Project Guide

## 📋 Overview

Unified modular digital ecosystem for genetics cataloging, product management, farm automation, and data visualization.

**Core Principle:** One universal entity model → One database → One admin panel → Multiple frontends

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    Admin Panel (Web UI)                  │
│              (CRUD for all entity types)                │
└────────────────────┬────────────────────────────────────┘
                     │
┌────────────────────┴────────────────────────────────────┐
│          FastAPI Backend (REST API)                      │
│  ┌──────────────────────────────────────────────────┐   │
│  │ POST/GET/PUT/DELETE /api/entities                │   │
│  │ POST/GET/PUT/DELETE /api/filters                 │   │
│  │ GET /api/entities?school=Skunk&rarity=Legendary  │   │
│  └──────────────────────────────────────────────────┘   │
└────────────────────┬────────────────────────────────────┘
                     │
┌────────────────────┴────────────────────────────────────┐
│        PostgreSQL / MongoDB Database                     │
│  ┌──────────────────────────────────────────────────┐   │
│  │ - Entity (universal model)                       │   │
│  │ - FilterConfig                                   │   │
│  │ - CatalogCategory                                │   │
│  │ - GrowthPhase (automation)                       │   │
│  │ - NutrientSchedule (automation)                  │   │
│  └──────────────────────────────────────────────────┘   │
└────────────────────┬────────────────────────────────────┘
                     │
  ┌──────────────────┼──────────────────┐
  │                  │                  │
  ▼                  ▼                  ▼
Public Catalog  Mobile App      IoT Layer
(Vue/React)     (Future)        (Future)
```

---

## 🧬 Universal Entity Model

Every object in the system is an `Entity` with:

```python
Entity {
  # Identity
  id                    # Unique ID
  name                  # Name (unique)
  type                  # culture | genetics | product | equipment | consumable
  
  # Classification (UX layer)
  school               # Skunk | Kush | Tropical | Dessert | Z | Exotic
  line                 # Breeder line name
  generation           # F1 | F2 | IBL | BX | S-line | Clone
  rarity               # Legendary | Epic | Rare | Common
  
  # Genetics
  parents[]            # Parent entity IDs (graph model)
  breeder              # Breeder name
  breeding_method      # Method used
  
  # Properties (JSON for flexibility)
  terpene_profile      # {myrcene: 0.5, limonene: 0.3, ...}
  traits               # {flowering_time: 60, yield: "high", ...}
  growth_parameters    # {min_temp: 18, max_temp: 28, humidity: 60}
  usage_context        # "indoor", "outdoor", "greenhouse"
  
  # Product fields
  sku                  # Stock Keeping Unit
  price                # Product price
  stock_quantity       # Quantity in stock
  supplier             # Supplier name
  
  # Metadata
  description          # Long description
  images[]             # Image URLs
  tags[]               # Custom tags
  status               # active | archived | planned
  is_featured          # Boolean flag
  
  # Timestamps
  created_at           # Creation timestamp
  updated_at           # Last update timestamp
}
```

---

## 🔧 Backend Structure

### Files
- **models.py** — SQLAlchemy ORM models
- **database.py** — Database connection & session management
- **schemas.py** — Pydantic validation schemas
- **main.py** — FastAPI app & routes
- **requirements.txt** — Python dependencies
- **.env.example** — Environment template

### API Endpoints

#### Entities
```
GET    /api/entities                    # List all (with filters)
GET    /api/entities/{id}               # Get single
POST   /api/entities                    # Create
PUT    /api/entities/{id}               # Update
DELETE /api/entities/{id}               # Delete
```

Query Parameters:
```
?skip=0&limit=50                        # Pagination
?entity_type=genetics                   # Filter by type
?school=Skunk                           # Filter by school
?rarity=Legendary                       # Filter by rarity
?search=Dutch%20Passion                 # Full-text search
```

#### Filters
```
GET    /api/filters                     # Get all filter configs
POST   /api/filters                     # Create filter config
```

#### Categories
```
GET    /api/categories                  # Get all categories
POST   /api/categories                  # Create category
```

#### Growth Phases
```
GET    /api/entities/{id}/phases        # Get phases
POST   /api/entities/{id}/phases        # Add phase
```

#### Nutrient Schedule
```
GET    /api/entities/{id}/nutrients     # Get schedule
POST   /api/entities/{id}/nutrients     # Add nutrient day
```

---

## 💻 Frontend (Public Catalog)

File: `frontend/index.html`

### Features
- **Dynamic card rendering** from API
- **Real-time filtering** by:
  - Search (name + description)
  - Type (genetics, culture, product, etc.)
  - School (Skunk, Kush, Tropical, etc.)
  - Rarity (Legendary, Epic, Rare, Common)
- **Rarity visualization** with CSS gradients & glows
- **Responsive grid** (mobile-first)
- **Card details**:
  - Entity image/emoji
  - Rarity badge with special styling
  - Metadata (school, line, generation)
  - Tags
  - Status & featured flag

### Customization Points
- API endpoint URL (line ~110): `const API_URL = 'http://localhost:8000/api'`
- Card styling in `<style>` section
- Entity emojis in `getEntityEmoji()` function

---

## 🎮 Admin Panel

File: `admin/index.html`

### Sections
1. **Entities** — Full CRUD for all objects
2. **Filters** — Manage filter configurations
3. **Categories** — Organize catalog sections
4. **Automation** — Growth phases & nutrient schedules
5. **Settings** — System configuration

### Key Features
- Tab-based navigation
- Live table loading from API
- Create/Edit/Delete operations
- Form validation
- Success/Error messaging

---

## 🚀 Quick Start

### 1. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy environment
cp .env.example .env

# Run migrations (auto-create tables)
python -c "from database import init_db; init_db()"

# Start server
python -m uvicorn main:app --reload
```

### 2. Create Sample Data

```bash
curl -X POST http://localhost:8000/api/entities \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Blue Dream",
    "type": "genetics",
    "school": "Skunk",
    "generation": "F1",
    "rarity": "Epic",
    "description": "Balanced hybrid with sweet blueberry flavor",
    "breeder": "Dutch Passion"
  }'
```

### 3. Access Frontends

- **Catalog:** http://localhost:3000 (or open `frontend/index.html` in browser)
- **Admin Panel:** http://localhost:3000/admin (or open `admin/index.html`)
- **API Docs:** http://localhost:8000/docs (auto-generated by FastAPI)

---

## 📊 Database Schema

### Tables

#### entity
- Primary table for all objects
- Normalized storage of genetics, products, cultures
- Flexible JSON fields for extensibility

#### entity_parents (many-to-many)
- Relationships between parent/child entities
- Supports complex genetic trees

#### filter_config
- Defines available filter options
- Controls UI filter dropdowns

#### catalog_category
- Organizes catalog sections
- Used for website navigation

#### growth_phase
- Phase definitions (Veg, Flowering, Harvest)
- Contains environmental parameters

#### nutrient_schedule
- Day-by-day nutrient dosing
- NPK + micro-nutrients

---

## 🎯 MVP Checklist

- [x] Unified entity model defined
- [x] Database schema created
- [x] FastAPI backend with CRUD
- [x] Public catalog frontend
- [x] Admin panel
- [x] Filter system
- [x] Growth automation tables
- [ ] Nutrient calculator
- [ ] Genetic tree visualization
- [ ] Image upload/CDN integration
- [ ] User authentication
- [ ] Export/Import (CSV, JSON)

---

## 🔮 Future Enhancements

### Phase 2
- [ ] Advanced genetics tree (D3.js visualization)
- [ ] Nutrient calculator with dosing recommendations
- [ ] Growth phase automation (IoT integration)
- [ ] Mobile app (React Native)

### Phase 3
- [ ] Multi-culture support (agro, exotics, decor)
- [ ] Farm operation logs
- [ ] Yield tracking & analytics
- [ ] Supplier integration

### Phase 4
- [ ] Machine learning for trait prediction
- [ ] Climate/lighting optimization
- [ ] Marketplace integration
- [ ] Community genetics database

---

## 📝 Configuration

### Environment Variables (.env)

```env
# Database
DATABASE_URL=postgresql://user:password@localhost/agtech_platform

# CORS
CORS_ORIGINS=http://localhost:3000,http://localhost:8080

# Debug
SQL_ECHO=False
```

### Database Options

**PostgreSQL (Recommended for production)**
```env
DATABASE_URL=postgresql://user:password@localhost:5432/agtech
```

**SQLite (Development)**
```env
DATABASE_URL=sqlite:///./agtech.db
```

**MongoDB (Flexible schema)**
```env
DATABASE_URL=mongodb://localhost:27017/agtech
```

---

## 🔐 Security Notes

- [ ] Add JWT authentication
- [ ] Implement role-based access control (Admin/Editor/Viewer)
- [ ] Rate limiting on API
- [ ] Input validation & sanitization
- [ ] CORS configuration for production
- [ ] Database connection pooling
- [ ] Secrets management (use environment variables)

---

## 📦 Deployment

### Docker (Recommended)

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Docker Compose

```yaml
version: '3.8'

services:
  db:
    image: postgres:15
    environment:
      POSTGRES_DB: agtech_platform
      POSTGRES_USER: agtech
      POSTGRES_PASSWORD: secure_password
    volumes:
      - pgdata:/var/lib/postgresql/data

  api:
    build: ./backend
    ports:
      - "8000:8000"
    environment:
      DATABASE_URL: postgresql://agtech:secure_password@db:5432/agtech_platform
    depends_on:
      - db

  web:
    image: nginx:alpine
    ports:
      - "3000:80"
    volumes:
      - ./frontend:/usr/share/nginx/html
      - ./admin:/usr/share/nginx/html/admin

volumes:
  pgdata:
```

---

## 📚 File Structure

```
agtech_platform/
├── backend/
│   ├── models.py           # SQLAlchemy ORM
│   ├── database.py         # DB connection
│   ├── schemas.py          # Pydantic schemas
│   ├── main.py             # FastAPI app
│   ├── requirements.txt    # Dependencies
│   └── .env.example        # Environment template
├── frontend/
│   └── index.html          # Public catalog
├── admin/
│   └── index.html          # Admin panel
├── docs/
│   ├── ARCHITECTURE.md     # This file
│   ├── API_REFERENCE.md    # API docs
│   └── DEPLOYMENT.md       # Deploy guide
└── docker-compose.yml      # Docker setup
```

---

## 🤝 Contributing

1. Follow the universal entity model
2. Add migrations for schema changes
3. Update OpenAPI docs (auto-generated)
4. Test all CRUD operations

---

## 📞 Support

For issues or questions:
1. Check API docs at `/docs`
2. Review database schema
3. Check console logs for errors
4. Verify environment variables

---

Generated: May 8, 2026
Version: 1.0.0
