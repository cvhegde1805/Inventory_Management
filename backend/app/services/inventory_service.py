"""
Inventory service — business logic for inventory CRUD operations.
"""

import math
import uuid
from typing import Optional

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.exceptions import ConflictError, NotFoundError
from app.core.logging import get_logger
from app.models.inventory import InventoryItem
from app.repositories.inventory_repo import InventoryRepository
from app.schemas.inventory import (
    InventoryFilterParams,
    InventoryItemCreate,
    InventoryItemResponse,
    InventoryItemUpdate,
    InventoryListResponse,
)

logger = get_logger(__name__)


def _to_response(item: InventoryItem) -> InventoryItemResponse:
    """Convert ORM model to Pydantic response schema."""
    return InventoryItemResponse(
        id=item.id,
        name=item.name,
        sku=item.sku,
        description=item.description,
        quantity=item.quantity,
        price=item.price,
        category=item.category,
        supplier=item.supplier,
        created_at=item.created_at,
        updated_at=item.updated_at,
        is_low_stock=item.quantity < settings.LOW_STOCK_THRESHOLD,
    )


class InventoryService:
    """Handles all inventory business logic."""

    def __init__(self, db: AsyncSession) -> None:
        self.db = db
        self.repo = InventoryRepository(db)

    async def create_item(self, data: InventoryItemCreate) -> InventoryItemResponse:
        """
        Create a new inventory item.

        Raises:
            ConflictError: If SKU is already in use.
        """
        if await self.repo.sku_exists(data.sku):
            raise ConflictError(f"SKU '{data.sku}' is already in use")

        item = InventoryItem(
            name=data.name,
            sku=data.sku,
            description=data.description,
            quantity=data.quantity,
            price=data.price,
            category=data.category,
            supplier=data.supplier,
        )
        item = await self.repo.create(item)
        logger.info("Inventory item created: sku=%s", item.sku)
        return _to_response(item)

    async def get_item(self, item_id: uuid.UUID) -> InventoryItemResponse:
        """
        Fetch a single inventory item by ID.

        Raises:
            NotFoundError: If item doesn't exist.
        """
        item = await self.repo.get_by_id(item_id)
        if not item:
            raise NotFoundError(f"Inventory item with id '{item_id}' not found")
        return _to_response(item)

    async def get_items(self, filters: InventoryFilterParams) -> InventoryListResponse:
        """
        Fetch filtered, sorted, paginated inventory items.
        """
        items, total = await self.repo.get_filtered(filters)
        pages = math.ceil(total / filters.page_size) if total > 0 else 0

        return InventoryListResponse(
            items=[_to_response(item) for item in items],
            total=total,
            page=filters.page,
            page_size=filters.page_size,
            pages=pages,
        )

    async def update_item(
        self,
        item_id: uuid.UUID,
        data: InventoryItemUpdate,
    ) -> InventoryItemResponse:
        """
        Update an inventory item (partial update supported).

        Raises:
            NotFoundError: If item doesn't exist.
            ConflictError: If new SKU is already in use by another item.
        """
        item = await self.repo.get_by_id(item_id)
        if not item:
            raise NotFoundError(f"Inventory item with id '{item_id}' not found")

        # Check SKU uniqueness if being changed
        if data.sku and data.sku != item.sku:
            if await self.repo.sku_exists(data.sku, exclude_id=item_id):
                raise ConflictError(f"SKU '{data.sku}' is already in use")

        update_data = data.model_dump(exclude_none=True)
        item = await self.repo.update(item, update_data)
        logger.info("Inventory item updated: id=%s", item_id)
        return _to_response(item)

    async def delete_item(self, item_id: uuid.UUID) -> None:
        """
        Delete an inventory item.

        Raises:
            NotFoundError: If item doesn't exist.
        """
        item = await self.repo.get_by_id(item_id)
        if not item:
            raise NotFoundError(f"Inventory item with id '{item_id}' not found")

        await self.repo.delete(item)
        logger.info("Inventory item deleted: id=%s", item_id)
