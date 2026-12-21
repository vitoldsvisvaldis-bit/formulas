> **MERGE REVIEW DRAFT — NOT APPROVED**
> Current summary retained as the primary source. Imported legacy content requires verification.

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

<!-- Legacy section imported for review: Universal Entity Model -->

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


<!-- Legacy section imported for review: Backend Structure -->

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


<!-- Legacy section imported for review: Frontend (Public Catalog) -->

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


<!-- Legacy section imported for review: Admin Panel -->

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


<!-- Legacy section imported for review: Database Schema -->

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


<!-- Legacy section imported for review: File Structure -->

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
