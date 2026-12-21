# Catalog Verification Record

**Date:** 2026-10-01  
**Scope:** catalog API/model tests, static-script parsing, and Compose configuration validation.  
**Not covered:** live Docker service startup, deployment TLS, approved inventory, backup restore, or payment/order processing.

## Automated evidence

| Check | Result | Scope |
|---|---|---|
| `python -m unittest -v test_api` in an isolated `uv` dependency environment | 7 passed | Health readiness, empty pagination contract, fail-closed writes, entity CRUD, filtering, validation, category relation, nested path/body consistency and SQLite cascade behavior |
| `python -m py_compile` on backend sources/tests | Passed | Python parser only |
| Node `new Function()` parse of storefront/admin inline scripts | Passed | JavaScript syntax only; no DOM/browser behavior |
| `docker compose config --quiet` with validation-only environment values | Passed | Compose interpolation and structure; no images built and no containers started |
| Browser smoke on local SQLite-backed preview | Passed | Catalog empty state, admin token connect/read, profile/card routes, all four pages at 312px/desktop without horizontal overflow or broken images; inquiry dialog opens; vCard payload serialization matches attached `.vcf` |

## Manual pre-deployment acceptance

- [ ] Start PostgreSQL/API/Nginx with deployment secrets supplied out-of-band.
- [ ] Confirm `GET /health` returns 200; stop database and confirm 503.
- [ ] Confirm unauthenticated entity/category writes return 401.
- [ ] Create a category, assign it to an entity, and verify public filter by category slug.
- [ ] Confirm XSS-like names/descriptions render as literal text in a browser.
- [x] Verify empty catalog renders honestly and inquiry dialog opens; non-empty persistence/email handoff needs approved real inventory browser test.
- [x] Validate vCard payload and attached `.vcf` fields; exercise a native browser file download/print on deployment browser.
- [ ] Back up and restore PostgreSQL before accepting business records.
- [ ] Test deployment behind HTTPS and verify only intended ports are exposed.

No unchecked item should be reported as passed. Capture date, command, environment and result when a gate is completed.
