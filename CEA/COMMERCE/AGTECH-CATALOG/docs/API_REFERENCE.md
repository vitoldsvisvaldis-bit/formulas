# Catalog API Reference

Base path: `/api`. OpenAPI is served at `/docs`; health is `GET /health`.

## Authentication

`GET` endpoints are public. All `POST`, `PUT`, and `DELETE` catalog endpoints require:

```http
Authorization: Bearer <ADMIN_API_TOKEN>
```

When `ADMIN_API_TOKEN` is unset, writes fail closed with HTTP 503. Invalid/missing bearer credentials return HTTP 401.

## Entities

### `GET /api/entities`

Query parameters: `skip` (default 0, minimum 0), `limit` (default 24, range 1–100), `type`, `school`, `rarity`, `search` (name/description), and `category` (category slug). Only `active` records are returned.

Response:

```json
{
  "items": [],
  "total": 0,
  "skip": 0,
  "limit": 24
}
```

### `GET /api/entities/{entity_id}`

Returns the entity or HTTP 404. This administrative detail endpoint may return non-active entries; public list results remain active-only.

### `POST /api/entities`

Requires admin bearer token. Returns HTTP 201. Required fields: nonblank `name` and `type`. Type: `culture`, `genetics`, `product`, `equipment`, `consumable`. Optional values include classification, description, JSON traits, media URLs, `price`, `currency`, `stock_quantity`, `parent_ids`, and `category_ids`.

Prices are nonnegative decimal amounts with at most two fractional digits. Currencies: `EUR`, `USD`, `GBP`. Stock cannot be negative. Duplicate name/SKU returns HTTP 409. Unknown parent/category IDs return HTTP 422.

### `PUT /api/entities/{entity_id}`

Requires admin bearer token. Partial update; unknown fields are rejected. `parent_ids` and `category_ids`, when supplied, replace their complete relation sets. Returns HTTP 404 for missing entity and HTTP 409 on duplicate name/SKU.

### `DELETE /api/entities/{entity_id}`

Requires admin bearer token. Returns HTTP 204. Related growth-phase, nutrient, parent, and category association rows cascade according to the database model. This is destructive; protect production data with backups and operator authorization.

## Categories and filters

- `GET /api/categories` returns categories ordered by position and name.
- `POST /api/categories` creates a category; requires admin token; returns HTTP 201. Slugs must be lowercase hyphen-separated ASCII (`irrigation-systems`).
- `GET /api/filters` returns active filter configuration.
- `POST /api/filters` creates filter configuration; requires admin token; returns HTTP 201.

Category update/delete and filter update/delete are not implemented in this baseline.

## Growth metadata

- `GET /api/entities/{id}/phases`
- `POST /api/entities/{id}/phases`
- `GET /api/entities/{id}/nutrients`
- `POST /api/entities/{id}/nutrients`

Every mutation requires admin token. Nested POST bodies include `entity_id`, which must match the path. Phase validation enforces positive duration, humidity 0–100, lighting 0–24 hours, and minimum temperature not exceeding maximum. These records are descriptive metadata only; they do not drive equipment.

## Error contract

| Status | Meaning |
|---|---|
| `201` | Resource created |
| `204` | Entity deleted |
| `401` | Invalid/missing admin bearer token |
| `404` | Entity not found |
| `409` | Unique constraint conflict |
| `422` | Invalid request or unknown relation ID |
| `503` | Database unavailable or write token not configured |
# API Reference — AgTech Platform

## Base URL
```
http://localhost:8000/api
```

## Authentication
Currently no auth required. For production, add JWT tokens.

---

## Entities Endpoints

### List Entities
```http
GET /api/entities?skip=0&limit=50&entity_type=genetics&school=Skunk&rarity=Legendary&search=blue
```

**Query Parameters:**
| Parameter | Type | Description |
|-----------|------|-------------|
| skip | integer | Pagination offset |
| limit | integer | Items per page (max 1000) |
| entity_type | string | Filter: genetics, culture, product, equipment, consumable |
| school | string | Filter: Skunk, Kush, Tropical, Dessert, Z, Exotic |
| rarity | string | Filter: Legendary, Epic, Rare, Common |
| search | string | Search in name & description |

**Response:**
```json
[
  {
    "id": 1,
    "name": "Blue Dream",
    "type": "genetics",
    "school": "Skunk",
    "line": "Dutch Passion",
    "generation": "F1",
    "rarity": "Epic",
    "description": "Balanced hybrid with sweet blueberry flavor",
    "breeder": "Dutch Passion",
    "breeding_method": "F1",
    "terpene_profile": {
      "myrcene": 0.5,
      "limonene": 0.3,
      "caryophyllene": 0.2
    },
    "traits": {
      "flowering_time": 60,
      "yield": "high",
      "potency": "strong"
    },
    "growth_parameters": {
      "min_temp": 18,
      "max_temp": 28,
      "humidity": 60
    },
    "usage_context": "indoor",
    "sku": null,
    "price": null,
    "stock_quantity": 0,
    "supplier": null,
    "images": ["blue_dream.jpg"],
    "status": "active",
    "is_featured": true,
    "tags": ["fast", "high-yield"],
    "created_at": "2026-05-08T10:00:00",
    "updated_at": "2026-05-08T10:00:00"
  }
]
```

---

### Get Single Entity
```http
GET /api/entities/{entity_id}
```

**Path Parameters:**
| Parameter | Type | Description |
|-----------|------|-------------|
| entity_id | integer | Entity ID |

**Response:** Same as above (single object)

---

### Create Entity
```http
POST /api/entities
Content-Type: application/json

{
  "name": "White Widow",
  "type": "genetics",
  "school": "Kush",
  "generation": "F1",
  "rarity": "Epic",
  "description": "Legendary balanced hybrid",
  "breeder": "Greenhouse Seeds",
  "breeding_method": "F1",
  "line": "Greenhouse",
  "parent_ids": [1, 2],
  "terpene_profile": {
    "limonene": 0.4,
    "myrcene": 0.3
  },
  "traits": {
    "flowering_time": 56,
    "yield": "medium",
    "potency": "very_strong"
  },
  "tags": ["balanced", "indoor"]
}
```

**Response:**
```json
{
  "id": 2,
  "name": "White Widow",
  "type": "genetics",
  ...
}
```

---

### Update Entity
```http
PUT /api/entities/{entity_id}
Content-Type: application/json

{
  "name": "White Widow",
  "rarity": "Legendary",
  "price": 49.99,
  "is_featured": true
}
```

**Response:** Updated entity object

---

### Delete Entity
```http
DELETE /api/entities/{entity_id}
```

**Response:**
```json
{
  "message": "Entity deleted"
}
```

---

## Filter Configuration Endpoints

### List Filters
```http
GET /api/filters
```

**Response:**
```json
[
  {
    "id": 1,
    "name": "School",
    "filter_key": "school",
    "values": ["Skunk", "Kush", "Tropical", "Dessert", "Z", "Exotic"],
    "description": "Plant breeding school/lineage",
    "position": 1,
    "is_active": true,
    "created_at": "2026-05-08T10:00:00"
  }
]
```

---

### Create Filter
```http
POST /api/filters
Content-Type: application/json

{
  "name": "Rarity",
  "filter_key": "rarity",
  "values": ["Legendary", "Epic", "Rare", "Common"],
  "description": "Collectibility rarity",
  "position": 2
}
```

---

## Catalog Category Endpoints

### List Categories
```http
GET /api/categories
```

**Response:**
```json
[
  {
    "id": 1,
    "name": "Genetics",
    "slug": "genetics",
    "description": "Genetic lines and seeds",
    "icon": "🧬",
    "position": 1,
    "created_at": "2026-05-08T10:00:00"
  }
]
```

---

### Create Category
```http
POST /api/categories
Content-Type: application/json

{
  "name": "Equipment",
  "slug": "equipment",
  "description": "Growing equipment and supplies",
  "icon": "⚙️",
  "position": 3
}
```

---

## Growth Phase Endpoints

### Get Phases
```http
GET /api/entities/{entity_id}/phases
```

**Response:**
```json
[
  {
    "id": 1,
    "entity_id": 1,
    "phase_name": "Vegetative",
    "duration_days": 30,
    "temperature_min": 18,
    "temperature_max": 25,
    "humidity": 65,
    "lighting_hours": 18,
    "npk": {
      "N": 10,
      "P": 5,
      "K": 8
    },
    "created_at": "2026-05-08T10:00:00"
  }
]
```

---

### Create Phase
```http
POST /api/entities/{entity_id}/phases
Content-Type: application/json

{
  "entity_id": 1,
  "phase_name": "Flowering",
  "duration_days": 60,
  "temperature_min": 18,
  "temperature_max": 26,
  "humidity": 55,
  "lighting_hours": 12,
  "npk": {
    "N": 5,
    "P": 10,
    "K": 12
  }
}
```

---

## Nutrient Schedule Endpoints

### Get Nutrient Schedule
```http
GET /api/entities/{entity_id}/nutrients
```

**Response:**
```json
[
  {
    "id": 1,
    "entity_id": 1,
    "day": 1,
    "n": 10.0,
    "p": 5.0,
    "k": 8.0,
    "ca": 2.0,
    "mg": 1.0,
    "fe": 0.05,
    "notes": "Initial vegetative feeding",
    "created_at": "2026-05-08T10:00:00"
  }
]
```

---

### Add Nutrient Entry
```http
POST /api/entities/{entity_id}/nutrients
Content-Type: application/json

{
  "entity_id": 1,
  "day": 15,
  "n": 8.0,
  "p": 4.0,
  "k": 6.0,
  "ca": 1.5,
  "mg": 0.8,
  "fe": 0.04,
  "notes": "Mid-stage vegetative"
}
```

---

## Error Responses

### 404 Not Found
```json
{
  "detail": "Entity not found"
}
```

### 422 Validation Error
```json
{
  "detail": [
    {
      "loc": ["body", "name"],
      "msg": "field required",
      "type": "value_error.missing"
    }
  ]
}
```

### 500 Internal Server Error
```json
{
  "detail": "Internal server error"
}
```

---

## Example Workflows

### 1. Create Complete Genetics Record

```bash
# Create entity
curl -X POST http://localhost:8000/api/entities \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Blue Dream",
    "type": "genetics",
    "school": "Skunk",
    "generation": "F1",
    "rarity": "Epic",
    "breeder": "Dutch Passion",
    "description": "Balanced hybrid"
  }'

# Add growth phases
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

# Add nutrient schedule
curl -X POST http://localhost:8000/api/entities/1/nutrients \
  -H "Content-Type: application/json" \
  -d '{
    "entity_id": 1,
    "day": 1,
    "n": 10, "p": 5, "k": 8,
    "ca": 2, "mg": 1, "fe": 0.05
  }'
```

### 2. Filter & Search
```bash
# Search by name
curl "http://localhost:8000/api/entities?search=blue"

# Filter by school
curl "http://localhost:8000/api/entities?school=Kush&rarity=Legendary"

# Pagination
curl "http://localhost:8000/api/entities?skip=0&limit=10"
```

---

## Documentation

Auto-generated Swagger UI: http://localhost:8000/docs
ReDoc Alternative: http://localhost:8000/redoc

---

Last Updated: May 8, 2026
Version: 1.0.0
