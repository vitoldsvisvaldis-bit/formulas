# Project Setup & Getting Started

## 📋 Prerequisites

- **Python 3.11+**
- **PostgreSQL 13+** (or SQLite for dev)
- **Node.js 16+** (optional, for frontend build tools)
- **Git**

---

## 🚀 Backend Setup

### 1. Clone & Navigate
```bash
cd agtech_platform/backend
```

### 2. Create Virtual Environment
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure Environment
```bash
# Copy environment template
cp .env.example .env

# Edit .env with your settings
# For development, SQLite is fine:
# DATABASE_URL=sqlite:///./agtech.db
```

### 5. Initialize Database
```bash
python -c "from database import init_db; init_db()"
```

This creates all tables automatically.

### 6. Load Sample Data (Optional)
```python
python -c "
from database import SessionLocal
from models import Entity, FilterConfig, CatalogCategory

db = SessionLocal()

# Create sample filters
filters = [
    FilterConfig(
        name='School',
        filter_key='school',
        values=['Skunk', 'Kush', 'Tropical', 'Dessert', 'Z', 'Exotic'],
        position=1
    ),
    FilterConfig(
        name='Rarity',
        filter_key='rarity',
        values=['Legendary', 'Epic', 'Rare', 'Common'],
        position=2
    )
]
db.add_all(filters)

# Create sample categories
categories = [
    CatalogCategory(
        name='Genetics',
        slug='genetics',
        description='Genetic lines and seeds',
        position=1
    ),
    CatalogCategory(
        name='Products',
        slug='products',
        description='Products and equipment',
        position=2
    )
]
db.add_all(categories)

db.commit()
print('✓ Sample data loaded')
"
```

### 7. Start API Server
```bash
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

**Output:**
```
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Application startup complete
```

Server is ready at: **http://localhost:8000**

---

## 💻 Frontend Setup

### Public Catalog
1. Open `frontend/index.html` in browser
2. Or serve with local server:
```bash
cd frontend
python -m http.server 8001
# Visit http://localhost:8001
```

### Admin Panel
1. Open `admin/index.html` in browser
2. Or serve at: `http://localhost:8001/admin/` (if using same server)

---

## 🔍 API Documentation

Once backend is running:

- **Swagger UI:** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc
- **OpenAPI JSON:** http://localhost:8000/openapi.json

---

## 📝 Creating First Entities

### Via API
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

### Via Admin Panel
1. Open http://localhost:3000/admin
2. Click "➕ New Entity"
3. Fill form:
   - Name: `Blue Dream`
   - Type: `Genetics`
   - School: `Skunk`
   - Rarity: `Epic`
4. Click "Save Entity"

---

## 🔗 Full Workflow Example

### Step 1: Create Genetic Line
```bash
curl -X POST http://localhost:8000/api/entities \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Blue Dream F1",
    "type": "genetics",
    "school": "Skunk",
    "line": "Dutch Passion",
    "generation": "F1",
    "rarity": "Epic",
    "breeder": "Dutch Passion",
    "breeding_method": "F1",
    "description": "Premium balanced hybrid"
  }'
# Response: {"id": 1, ...}
```

### Step 2: Add Growth Phase
```bash
curl -X POST http://localhost:8000/api/entities/1/phases \
  -H "Content-Type: application/json" \
  -d '{
    "entity_id": 1,
    "phase_name": "Vegetative",
    "duration_days": 30,
    "temperature_min": 18,
    "temperature_max": 25,
    "humidity": 65,
    "lighting_hours": 18,
    "npk": {"N": 10, "P": 5, "K": 8}
  }'
```

### Step 3: Add Nutrient Schedule
```bash
curl -X POST http://localhost:8000/api/entities/1/nutrients \
  -H "Content-Type: application/json" \
  -d '{
    "entity_id": 1,
    "day": 1,
    "n": 10.0,
    "p": 5.0,
    "k": 8.0,
    "ca": 2.0,
    "mg": 1.0,
    "fe": 0.05,
    "notes": "Initial vegetative feeding"
  }'
```

### Step 4: View in Catalog
Visit **http://localhost:3000**
- See "Blue Dream F1" card
- Filter by School: Skunk → shows it
- Filter by Rarity: Epic → shows it
- Search: "Blue" → shows it

---

## 🐳 Docker Setup (Optional)

### Using Docker Compose
```bash
docker-compose up -d
```

This starts:
- PostgreSQL database
- FastAPI backend on :8000
- Nginx frontend on :3000

### Manual Docker Build
```bash
# Build image
docker build -t agtech-api ./backend

# Run container
docker run -p 8000:8000 -e DATABASE_URL=sqlite:///./agtech.db agtech-api
```

---

## 🧪 Testing

### Test Entity Creation
```bash
curl -X POST http://localhost:8000/api/entities \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Test Entity",
    "type": "culture",
    "school": "Tropical",
    "rarity": "Common"
  }' && echo "✓ Success"
```

### Test List All
```bash
curl http://localhost:8000/api/entities | jq '.'
```

### Test Search
```bash
curl "http://localhost:8000/api/entities?search=test&school=Tropical"
```

### Health Check
```bash
curl http://localhost:8000/health
# Response: {"status": "healthy", "version": "1.0.0"}
```

---

## 🔧 Development Tips

### Hot Reload
Backend automatically reloads on file changes (with `--reload` flag).

### Database Reset
```bash
rm agtech.db  # If using SQLite
python -c "from database import init_db; init_db()"
```

### View Logs
```bash
# SQLAlchemy SQL logging (edit .env)
SQL_ECHO=True
```

### CORS Issues
If frontend can't reach API, check:
1. Backend is running on `http://localhost:8000`
2. CORS origins in `.env` include frontend URL
3. Browser console for specific error

---

## 📦 Production Checklist

- [ ] Use PostgreSQL (not SQLite)
- [ ] Set strong `ADMIN_SECRET_KEY` in .env
- [ ] Configure CORS for allowed origins only
- [ ] Enable HTTPS/SSL
- [ ] Set `SQL_ECHO=False`
- [ ] Use proper secret management (AWS Secrets Manager, etc.)
- [ ] Enable database backups
- [ ] Set up monitoring & alerting
- [ ] Implement rate limiting
- [ ] Add authentication/authorization
- [ ] Use environment-specific configs

---

## 🆘 Troubleshooting

### Port Already in Use
```bash
# Find process on port 8000
lsof -i :8000  # macOS/Linux
netstat -ano | findstr :8000  # Windows

# Kill process
kill -9 <PID>  # macOS/Linux
taskkill /PID <PID> /F  # Windows
```

### Database Connection Error
```
ERROR: cannot connect to database at 'localhost:5432'
```
→ Check PostgreSQL is running & connection string is correct

### ModuleNotFoundError
```
ERROR: No module named 'fastapi'
```
→ Activate venv & run `pip install -r requirements.txt`

### CORS Error
```
Access to XMLHttpRequest blocked by CORS policy
```
→ Update CORS_ORIGINS in .env to include frontend URL

---

## 📚 Next Steps

1. ✅ Backend running at `http://localhost:8000`
2. ✅ Frontend at `http://localhost:3000` (open `frontend/index.html`)
3. ✅ Admin panel at `http://localhost:3000/admin`
4. Create sample entities via admin or API
5. Explore API docs at `http://localhost:8000/docs`
6. Customize frontend styling & components
7. Add authentication & authorization
8. Deploy to production!

---

Generated: May 8, 2026
Version: 1.0.0
