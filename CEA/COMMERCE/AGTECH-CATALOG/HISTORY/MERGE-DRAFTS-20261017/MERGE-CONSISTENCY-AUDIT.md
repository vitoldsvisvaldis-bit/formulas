# AgTech Catalog — Merge Consistency Audit

- Scope: generated review drafts compared with active API route declarations.
- This is a static documentation audit, not a runtime test.
- No production files were modified.

## Active API routes

- `DELETE /api/entities/{}`
- `GET /api/categories`
- `GET /api/entities`
- `GET /api/entities/{}`
- `GET /api/entities/{}/nutrients`
- `GET /api/entities/{}/phases`
- `GET /api/filters`
- `GET /health`
- `POST /api/categories`
- `POST /api/entities`
- `POST /api/entities/{}/nutrients`
- `POST /api/entities/{}/phases`
- `POST /api/filters`
- `PUT /api/entities/{}`

## Draft analysis

### `README.merged-review-draft.md`

- SHA-256: `4ca3d02413ba4cf878bb0181c5f654ef3ce8ba322ed294b52ef3cf96da1a5704`
- Lines: 219
- Repeated H1–H3 headings: none detected.
- Distinct route references found: 0
- Active routes not explicitly referenced: 14
- Active routes to check for documentation coverage:
  - `DELETE /api/entities/{}`
  - `GET /api/categories`
  - `GET /api/entities`
  - `GET /api/entities/{}`
  - `GET /api/entities/{}/nutrients`
  - `GET /api/entities/{}/phases`
  - `GET /api/filters`
  - `GET /health`
  - `POST /api/categories`
  - `POST /api/entities`
  - `POST /api/entities/{}/nutrients`
  - `POST /api/entities/{}/phases`
  - `POST /api/filters`
  - `PUT /api/entities/{}`
- Route references not matching a direct decorator: 0
- Statements requiring manual verification:
  - `OLD_PORT_3000` L159: # → Open http://localhost:3000
  - `OLD_PORT_3000` L178: CORS_ORIGINS=http://localhost:3000,http://localhost:8080

### `API_REFERENCE.merged-review-draft.md`

- SHA-256: `a647cf7968537ed4d1149e4f58809ec251ca9937ddb692390732dffc284fe41a`
- Lines: 140
- Repeated H1–H3 headings: none detected.
- Distinct route references found: 14
- Active routes not explicitly referenced: 0
- Route references not matching a direct decorator: 0
- No configured warning patterns detected.

### `ARCHITECTURE.merged-review-draft.md`

- SHA-256: `7a363515008dd8dd11ce3f5040b4000ca4e6e0424e535d42fa29146129a270e3`
- Lines: 291
- Repeated H1–H3 headings: none detected.
- Distinct route references found: 13
- Active routes not explicitly referenced: 1
- Active routes to check for documentation coverage:
  - `GET /health`
- Route references not matching a direct decorator: 0
- Statements requiring manual verification:
  - `JWT_CLAIM` L65: - No JWT, roles, token rotation, or admin user management; one shared deployment token gates writes.

### `DEPLOYMENT.merged-review-draft.md`

- SHA-256: `bca5c0f28931b7d34a39089166bad3eb3e8c2d8596208fd6471f247bf31530e3`
- Lines: 210
- Repeated H1–H3 headings: none detected.
- Distinct route references found: 1
- Active routes not explicitly referenced: 13
- Active routes to check for documentation coverage:
  - `DELETE /api/entities/{}`
  - `GET /api/categories`
  - `GET /api/entities`
  - `GET /api/entities/{}`
  - `GET /api/entities/{}/nutrients`
  - `GET /api/entities/{}/phases`
  - `GET /api/filters`
  - `POST /api/categories`
  - `POST /api/entities`
  - `POST /api/entities/{}/nutrients`
  - `POST /api/entities/{}/phases`
  - `POST /api/filters`
  - `PUT /api/entities/{}`
- Route references not matching a direct decorator: 0
- No configured warning patterns detected.

## Deployment configuration inputs

- Environment variable references found in Compose:
  - `ADMIN_API_TOKEN`
  - `CORS_ORIGINS`
  - `POSTGRES_PASSWORD`
  - `WEB_BIND_ADDRESS`

## Interpretation limits

- A route absent from direct decorators might be mounted through a router.
- A documented route mismatch is a review finding, not proof of a defect.
- Keyword matches are candidates for review, not automatic factual verdicts.
- This report does not test application startup, database connectivity, or UI behavior.

## Integrity

- Active implementation SHA-256: `17834134c264f474bee4405606f414ac7052636e72c3c9fe05af2cf3ac257b4d`
- Compose SHA-256: `3bca74e836d869670a58e3fd0b1ea77d588e92f296a4902629039c4e4bd25121`
- Source documentation and implementation files were read only.
