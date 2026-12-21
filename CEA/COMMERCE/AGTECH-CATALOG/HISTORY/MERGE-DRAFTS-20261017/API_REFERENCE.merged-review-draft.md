> **MERGE REVIEW DRAFT — NOT APPROVED**
> Current summary retained as the primary source. Imported legacy content requires verification.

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

<!-- Legacy section imported for review: Example Workflows -->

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
