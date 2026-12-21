# Copyright (c) 2026 Golden Greens Crop. All rights reserved.
"""Isolated API contract tests using an in-memory SQLite database."""

import os
import unittest

import httpx
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from database import get_db
from main import app
from models import Base


class CatalogApiTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.engine = create_engine(
            "sqlite://",
            connect_args={"check_same_thread": False},
            poolclass=StaticPool,
        )

        def enable_foreign_keys(connection, _record):
            cursor = connection.cursor()
            try:
                cursor.execute("PRAGMA foreign_keys=ON")
            finally:
                cursor.close()

        event.listen(self.engine, "connect", enable_foreign_keys)
        Base.metadata.create_all(bind=self.engine)
        self.session_factory = sessionmaker(bind=self.engine, autoflush=False)

        def override_get_db():
            session = self.session_factory()
            try:
                yield session
            finally:
                session.close()

        app.dependency_overrides[get_db] = override_get_db
        os.environ["ADMIN_API_TOKEN"] = "test-admin-token"
        self.client = httpx.AsyncClient(
            transport=httpx.ASGITransport(app=app),
            base_url="http://test",
        )
        self.admin_headers = {"Authorization": "Bearer test-admin-token"}

    async def asyncTearDown(self):
        await self.client.aclose()
        app.dependency_overrides.clear()
        os.environ.pop("ADMIN_API_TOKEN", None)
        self.engine.dispose()

    async def test_health_checks_database(self):
        response = await self.client.get("/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["status"], "ready")

    async def test_public_catalog_has_stable_pagination_envelope(self):
        response = await self.client.get("/api/entities?skip=0&limit=10")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"items": [], "total": 0, "skip": 0, "limit": 10})

    async def test_writes_fail_closed_without_admin_token(self):
        response = await self.client.post(
            "/api/entities",
            json={"name": "Valve", "type": "equipment"},
        )
        self.assertEqual(response.status_code, 401)

    async def test_create_update_filter_and_delete_entity(self):
        category_response = await self.client.post(
            "/api/categories",
            headers=self.admin_headers,
            json={"name": "Irrigation", "slug": "irrigation", "position": 1},
        )
        self.assertEqual(category_response.status_code, 201)
        category_id = category_response.json()["id"]
        created = await self.client.post(
            "/api/entities",
            headers=self.admin_headers,
            json={"name": "  Edge Valve  ", "type": "equipment", "stock_quantity": 2, "category_ids": [category_id]},
        )
        self.assertEqual(created.status_code, 201)
        entity = created.json()
        self.assertEqual(entity["name"], "Edge Valve")
        self.assertEqual(entity["currency"], "EUR")
        self.assertEqual(entity["category_ids"], [category_id])
        entity_id = entity["id"]

        updated = await self.client.put(
            f"/api/entities/{entity_id}",
            headers=self.admin_headers,
            json={"price": 18.5, "currency": "EUR", "stock_quantity": 4, "status": "active"},
        )
        self.assertEqual(updated.status_code, 200)
        self.assertEqual(updated.json()["stock_quantity"], 4)
        self.assertEqual(updated.json()["price"], "18.50")

        listed = await self.client.get("/api/entities?type=equipment&search=valve&category=irrigation")
        self.assertEqual(listed.status_code, 200)
        self.assertEqual(listed.json()["total"], 1)
        self.assertEqual(listed.json()["items"][0]["id"], entity_id)

        deleted = await self.client.delete(f"/api/entities/{entity_id}", headers=self.admin_headers)
        self.assertEqual(deleted.status_code, 204)
        missing = await self.client.get(f"/api/entities/{entity_id}")
        self.assertEqual(missing.status_code, 404)

    async def test_rejects_invalid_entities_and_updates(self):
        invalid_type = await self.client.post(
            "/api/entities",
            headers=self.admin_headers,
            json={"name": "Unknown", "type": "unknown"},
        )
        self.assertEqual(invalid_type.status_code, 422)

        negative_price = await self.client.post(
            "/api/entities",
            headers=self.admin_headers,
            json={"name": "Invalid Price", "type": "product", "price": -1},
        )
        self.assertEqual(negative_price.status_code, 422)

        extra_field = await self.client.put(
            "/api/entities/1",
            headers=self.admin_headers,
            json={"unowned_field": True},
        )
        self.assertEqual(extra_field.status_code, 422)

    async def test_growth_phase_path_and_payload_must_match(self):
        created = await self.client.post(
            "/api/entities",
            headers=self.admin_headers,
            json={"name": "Test Culture", "type": "culture"},
        )
        entity_id = created.json()["id"]
        response = await self.client.post(
            f"/api/entities/{entity_id}/phases",
            headers=self.admin_headers,
            json={
                "entity_id": entity_id + 1,
                "phase_name": "Initial",
                "duration_days": 5,
                "temperature_min": 20,
                "temperature_max": 24,
                "humidity": 60,
                "lighting_hours": 16,
                "npk": {"N": 1, "P": 1, "K": 1},
            },
        )
        self.assertEqual(response.status_code, 422)

    async def test_delete_cascades_cultivation_metadata(self):
        created = await self.client.post(
            "/api/entities",
            headers=self.admin_headers,
            json={"name": "Cascade Test", "type": "culture"},
        )
        entity_id = created.json()["id"]
        phase = await self.client.post(
            f"/api/entities/{entity_id}/phases",
            headers=self.admin_headers,
            json={
                "entity_id": entity_id,
                "phase_name": "Start",
                "duration_days": 1,
                "temperature_min": 20,
                "temperature_max": 25,
                "humidity": 50,
                "lighting_hours": 12,
                "npk": {"N": 1, "P": 1, "K": 1},
            },
        )
        self.assertEqual(phase.status_code, 201)

        deleted = await self.client.delete(f"/api/entities/{entity_id}", headers=self.admin_headers)
        self.assertEqual(deleted.status_code, 204)
        session = self.session_factory()
        try:
            from models import GrowthPhase

            self.assertEqual(session.query(GrowthPhase).filter_by(entity_id=entity_id).count(), 0)
        finally:
            session.close()


if __name__ == "__main__":
    unittest.main()
