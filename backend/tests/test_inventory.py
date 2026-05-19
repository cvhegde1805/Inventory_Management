"""
Tests for inventory CRUD endpoints.

Covers: create, read, update, delete, search, filter, sort, pagination, RBAC.
"""

import uuid
from decimal import Decimal

import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.inventory import InventoryItem
from app.models.user import User


async def create_test_item(
    db_session: AsyncSession,
    name: str = "Test Item",
    sku: str = "TEST-001",
    quantity: int = 50,
    price: float = 99.99,
    category: str = "Electronics",
    supplier: str = "Test Supplier",
) -> InventoryItem:
    """Helper to directly insert an inventory item into the test DB."""
    item = InventoryItem(
        name=name,
        sku=sku,
        description=f"Description for {name}",
        quantity=quantity,
        price=Decimal(str(price)),
        category=category,
        supplier=supplier,
    )
    db_session.add(item)
    await db_session.flush()
    await db_session.refresh(item)
    return item


class TestCreateItem:
    """Tests for POST /api/v1/inventory"""

    async def test_admin_can_create(
        self, client: AsyncClient, admin_headers: dict
    ) -> None:
        response = await client.post(
            "/api/v1/inventory",
            json={
                "name": "Laptop",
                "sku": "LAPTOP-001",
                "description": "High-performance laptop",
                "quantity": 10,
                "price": 1299.99,
                "category": "Electronics",
                "supplier": "TechCorp",
            },
            headers=admin_headers,
        )
        assert response.status_code == 201
        data = response.json()
        assert data["name"] == "Laptop"
        assert data["sku"] == "LAPTOP-001"
        assert data["quantity"] == 10
        assert float(data["price"]) == 1299.99
        assert "id" in data
        assert "created_at" in data

    async def test_viewer_cannot_create(
        self, client: AsyncClient, viewer_headers: dict
    ) -> None:
        response = await client.post(
            "/api/v1/inventory",
            json={
                "name": "Monitor",
                "sku": "MON-001",
                "quantity": 5,
                "price": 299.99,
                "category": "Electronics",
            },
            headers=viewer_headers,
        )
        assert response.status_code == 403

    async def test_unauthenticated_cannot_create(self, client: AsyncClient) -> None:
        response = await client.post(
            "/api/v1/inventory",
            json={"name": "Mouse", "sku": "MOUSE-001", "category": "Peripherals"},
        )
        assert response.status_code == 401

    async def test_duplicate_sku_rejected(
        self,
        client: AsyncClient,
        admin_headers: dict,
        db_session: AsyncSession,
    ) -> None:
        await create_test_item(db_session, sku="DUPE-001")
        response = await client.post(
            "/api/v1/inventory",
            json={
                "name": "Another Item",
                "sku": "DUPE-001",  # duplicate
                "quantity": 1,
                "price": 9.99,
                "category": "Test",
            },
            headers=admin_headers,
        )
        assert response.status_code == 409

    async def test_negative_quantity_rejected(
        self, client: AsyncClient, admin_headers: dict
    ) -> None:
        response = await client.post(
            "/api/v1/inventory",
            json={
                "name": "Bad Item",
                "sku": "BAD-QTY",
                "quantity": -5,
                "price": 9.99,
                "category": "Test",
            },
            headers=admin_headers,
        )
        assert response.status_code == 422

    async def test_create_item_is_low_stock_flagged(
        self, client: AsyncClient, admin_headers: dict
    ) -> None:
        response = await client.post(
            "/api/v1/inventory",
            json={
                "name": "Rare Item",
                "sku": "RARE-001",
                "quantity": 3,  # below low_stock threshold of 10
                "price": 9.99,
                "category": "Test",
            },
            headers=admin_headers,
        )
        assert response.status_code == 201
        assert response.json()["is_low_stock"] is True


class TestGetItem:
    """Tests for GET /api/v1/inventory/{id}"""

    async def test_get_item_success(
        self,
        client: AsyncClient,
        admin_headers: dict,
        db_session: AsyncSession,
    ) -> None:
        item = await create_test_item(db_session, sku="GET-001")
        response = await client.get(
            f"/api/v1/inventory/{item.id}",
            headers=admin_headers,
        )
        assert response.status_code == 200
        assert response.json()["id"] == str(item.id)
        assert response.json()["sku"] == "GET-001"

    async def test_viewer_can_get_item(
        self,
        client: AsyncClient,
        viewer_headers: dict,
        db_session: AsyncSession,
    ) -> None:
        item = await create_test_item(db_session, sku="VIEW-001")
        response = await client.get(
            f"/api/v1/inventory/{item.id}",
            headers=viewer_headers,
        )
        assert response.status_code == 200

    async def test_get_nonexistent_item(
        self, client: AsyncClient, admin_headers: dict
    ) -> None:
        response = await client.get(
            f"/api/v1/inventory/{uuid.uuid4()}",
            headers=admin_headers,
        )
        assert response.status_code == 404

    async def test_get_item_unauthenticated(
        self, client: AsyncClient, db_session: AsyncSession
    ) -> None:
        item = await create_test_item(db_session, sku="UNAUTH-001")
        response = await client.get(f"/api/v1/inventory/{item.id}")
        assert response.status_code == 401


class TestListItems:
    """Tests for GET /api/v1/inventory"""

    async def test_list_returns_items(
        self,
        client: AsyncClient,
        admin_headers: dict,
        db_session: AsyncSession,
    ) -> None:
        await create_test_item(db_session, sku="LIST-001")
        await create_test_item(db_session, sku="LIST-002")
        response = await client.get("/api/v1/inventory", headers=admin_headers)
        assert response.status_code == 200
        data = response.json()
        assert "items" in data
        assert "total" in data
        assert "page" in data
        assert "pages" in data

    async def test_pagination(
        self,
        client: AsyncClient,
        admin_headers: dict,
        db_session: AsyncSession,
    ) -> None:
        for i in range(5):
            await create_test_item(db_session, sku=f"PAGE-{i:03d}", name=f"Item {i}")

        response = await client.get(
            "/api/v1/inventory?page=1&page_size=2",
            headers=admin_headers,
        )
        assert response.status_code == 200
        data = response.json()
        assert len(data["items"]) <= 2
        assert data["page"] == 1
        assert data["page_size"] == 2

    async def test_search_by_name(
        self,
        client: AsyncClient,
        admin_headers: dict,
        db_session: AsyncSession,
    ) -> None:
        await create_test_item(db_session, name="Wireless Keyboard", sku="KB-WIRELESS")
        await create_test_item(db_session, name="Wired Mouse", sku="MOUSE-WIRED")

        response = await client.get(
            "/api/v1/inventory?search=Wireless",
            headers=admin_headers,
        )
        assert response.status_code == 200
        items = response.json()["items"]
        assert all("wireless" in item["name"].lower() for item in items)

    async def test_search_by_sku(
        self,
        client: AsyncClient,
        admin_headers: dict,
        db_session: AsyncSession,
    ) -> None:
        await create_test_item(db_session, sku="UNIQUE-SKU-XYZ")
        response = await client.get(
            "/api/v1/inventory?search=UNIQUE-SKU",
            headers=admin_headers,
        )
        assert response.status_code == 200
        assert response.json()["total"] >= 1

    async def test_filter_by_category(
        self,
        client: AsyncClient,
        admin_headers: dict,
        db_session: AsyncSession,
    ) -> None:
        await create_test_item(db_session, sku="FURN-001", category="Furniture")
        await create_test_item(db_session, sku="ELEC-FCAT", category="Electronics")

        response = await client.get(
            "/api/v1/inventory?category=Furniture",
            headers=admin_headers,
        )
        assert response.status_code == 200
        items = response.json()["items"]
        assert all(item["category"] == "Furniture" for item in items)

    async def test_low_stock_filter(
        self,
        client: AsyncClient,
        admin_headers: dict,
        db_session: AsyncSession,
    ) -> None:
        await create_test_item(db_session, sku="LOW-STOCK-001", quantity=2)
        await create_test_item(db_session, sku="HIGH-STOCK-001", quantity=100)

        response = await client.get(
            "/api/v1/inventory?low_stock=true",
            headers=admin_headers,
        )
        assert response.status_code == 200
        items = response.json()["items"]
        assert all(item["quantity"] < 10 for item in items)

    async def test_sort_by_price_asc(
        self,
        client: AsyncClient,
        admin_headers: dict,
        db_session: AsyncSession,
    ) -> None:
        await create_test_item(db_session, sku="PRICE-HIGH", price=999.99)
        await create_test_item(db_session, sku="PRICE-LOW", price=9.99)

        response = await client.get(
            "/api/v1/inventory?sort_by=price&sort_order=asc",
            headers=admin_headers,
        )
        assert response.status_code == 200
        items = response.json()["items"]
        if len(items) >= 2:
            prices = [float(item["price"]) for item in items]
            assert prices == sorted(prices)

    async def test_invalid_sort_field(
        self, client: AsyncClient, admin_headers: dict
    ) -> None:
        response = await client.get(
            "/api/v1/inventory?sort_by=invalid_field",
            headers=admin_headers,
        )
        assert response.status_code == 422


class TestUpdateItem:
    """Tests for PUT /api/v1/inventory/{id}"""

    async def test_admin_can_update(
        self,
        client: AsyncClient,
        admin_headers: dict,
        db_session: AsyncSession,
    ) -> None:
        item = await create_test_item(db_session, sku="UPD-001", quantity=10)
        response = await client.put(
            f"/api/v1/inventory/{item.id}",
            json={"quantity": 50, "price": 149.99},
            headers=admin_headers,
        )
        assert response.status_code == 200
        data = response.json()
        assert data["quantity"] == 50
        assert float(data["price"]) == 149.99

    async def test_viewer_cannot_update(
        self,
        client: AsyncClient,
        viewer_headers: dict,
        db_session: AsyncSession,
    ) -> None:
        item = await create_test_item(db_session, sku="UPD-VIEW-001")
        response = await client.put(
            f"/api/v1/inventory/{item.id}",
            json={"quantity": 99},
            headers=viewer_headers,
        )
        assert response.status_code == 403

    async def test_update_nonexistent_item(
        self, client: AsyncClient, admin_headers: dict
    ) -> None:
        response = await client.put(
            f"/api/v1/inventory/{uuid.uuid4()}",
            json={"quantity": 5},
            headers=admin_headers,
        )
        assert response.status_code == 404

    async def test_update_to_duplicate_sku(
        self,
        client: AsyncClient,
        admin_headers: dict,
        db_session: AsyncSession,
    ) -> None:
        item1 = await create_test_item(db_session, sku="ORIG-001")
        item2 = await create_test_item(db_session, sku="ORIG-002")
        response = await client.put(
            f"/api/v1/inventory/{item2.id}",
            json={"sku": "ORIG-001"},  # already used by item1
            headers=admin_headers,
        )
        assert response.status_code == 409


class TestDeleteItem:
    """Tests for DELETE /api/v1/inventory/{id}"""

    async def test_admin_can_delete(
        self,
        client: AsyncClient,
        admin_headers: dict,
        db_session: AsyncSession,
    ) -> None:
        item = await create_test_item(db_session, sku="DEL-001")
        response = await client.delete(
            f"/api/v1/inventory/{item.id}",
            headers=admin_headers,
        )
        assert response.status_code == 200
        assert "deleted" in response.json()["message"]

    async def test_viewer_cannot_delete(
        self,
        client: AsyncClient,
        viewer_headers: dict,
        db_session: AsyncSession,
    ) -> None:
        item = await create_test_item(db_session, sku="DEL-VIEW-001")
        response = await client.delete(
            f"/api/v1/inventory/{item.id}",
            headers=viewer_headers,
        )
        assert response.status_code == 403

    async def test_delete_nonexistent(
        self, client: AsyncClient, admin_headers: dict
    ) -> None:
        response = await client.delete(
            f"/api/v1/inventory/{uuid.uuid4()}",
            headers=admin_headers,
        )
        assert response.status_code == 404

    async def test_deleted_item_returns_404(
        self,
        client: AsyncClient,
        admin_headers: dict,
        db_session: AsyncSession,
    ) -> None:
        item = await create_test_item(db_session, sku="DEL-GONE-001")
        await client.delete(
            f"/api/v1/inventory/{item.id}",
            headers=admin_headers,
        )
        # Now try to fetch it
        response = await client.get(
            f"/api/v1/inventory/{item.id}",
            headers=admin_headers,
        )
        assert response.status_code == 404
