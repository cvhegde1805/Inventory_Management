"""Inventory service with transaction tracking and dashboard stats."""

import math
import uuid
from typing import Optional

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.exceptions import ConflictError, NotFoundError
from app.core.logging import get_logger
from app.models.inventory import InventoryItem
from app.models.transaction import TransactionType
from app.models.user import User
from app.repositories.inventory_repo import InventoryRepository
from app.repositories.transaction_repo import TransactionRepository
from app.schemas.inventory import (
    InventoryFilterParams,
    InventoryItemCreate,
    InventoryItemResponse,
    InventoryItemUpdate,
    InventoryListResponse,
)

logger = get_logger(__name__)


def _to_response(item: InventoryItem) -> InventoryItemResponse:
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
    def __init__(self, db: AsyncSession) -> None:
        self.db = db
        self.repo = InventoryRepository(db)
        self.tx_repo = TransactionRepository(db)

    async def create_item(self, data: InventoryItemCreate, current_user: Optional[User] = None) -> InventoryItemResponse:
        if await self.repo.sku_exists(data.sku):
            raise ConflictError(f"SKU '{data.sku}' is already in use")
        item = InventoryItem(
            name=data.name, sku=data.sku, description=data.description,
            quantity=data.quantity, price=data.price, category=data.category,
            supplier=data.supplier,
        )
        item = await self.repo.create(item)
        await self.tx_repo.create_transaction(
            item_id=item.id, item_name=item.name, item_sku=item.sku,
            transaction_type=TransactionType.CREATED,
            performed_by_id=current_user.id if current_user else None,
            performed_by_username=current_user.username if current_user else "system",
            quantity_before=0, quantity_after=item.quantity,
            price_after=str(item.price),
        )
        return _to_response(item)

    async def get_item(self, item_id: uuid.UUID) -> InventoryItemResponse:
        item = await self.repo.get_by_id(item_id)
        if not item:
            raise NotFoundError(f"Inventory item '{item_id}' not found")
        return _to_response(item)

    async def get_items(self, filters: InventoryFilterParams) -> InventoryListResponse:
        items, total = await self.repo.get_filtered(filters)
        pages = math.ceil(total / filters.page_size) if total > 0 else 0
        return InventoryListResponse(
            items=[_to_response(i) for i in items],
            total=total, page=filters.page,
            page_size=filters.page_size, pages=pages,
        )

    async def update_item(self, item_id: uuid.UUID, data: InventoryItemUpdate, current_user: Optional[User] = None) -> InventoryItemResponse:
        item = await self.repo.get_by_id(item_id)
        if not item:
            raise NotFoundError(f"Inventory item '{item_id}' not found")
        if data.sku and data.sku != item.sku:
            if await self.repo.sku_exists(data.sku, exclude_id=item_id):
                raise ConflictError(f"SKU '{data.sku}' is already in use")
        old_quantity = item.quantity
        old_price = str(item.price)
        update_data = data.model_dump(exclude_none=True)
        item = await self.repo.update(item, update_data)
        tx_type = TransactionType.UPDATED
        if data.quantity is not None and data.quantity != old_quantity:
            tx_type = TransactionType.STOCK_IN if data.quantity > old_quantity else TransactionType.STOCK_OUT
        elif data.price is not None and str(data.price) != old_price:
            tx_type = TransactionType.PRICE_CHANGE
        await self.tx_repo.create_transaction(
            item_id=item.id, item_name=item.name, item_sku=item.sku,
            transaction_type=tx_type,
            performed_by_id=current_user.id if current_user else None,
            performed_by_username=current_user.username if current_user else "system",
            quantity_before=old_quantity if data.quantity is not None else None,
            quantity_after=item.quantity if data.quantity is not None else None,
            price_before=old_price if data.price is not None else None,
            price_after=str(item.price) if data.price is not None else None,
        )
        return _to_response(item)

    async def delete_item(self, item_id: uuid.UUID, current_user: Optional[User] = None) -> None:
        item = await self.repo.get_by_id(item_id)
        if not item:
            raise NotFoundError(f"Inventory item '{item_id}' not found")
        await self.tx_repo.create_transaction(
            item_id=None, item_name=item.name, item_sku=item.sku,
            transaction_type=TransactionType.DELETED,
            performed_by_id=current_user.id if current_user else None,
            performed_by_username=current_user.username if current_user else "system",
            quantity_before=item.quantity, quantity_after=0,
            notes="Item permanently deleted",
        )
        await self.repo.delete(item)

    async def get_dashboard_stats(self) -> dict:
        from sqlalchemy import func, select
        total = (await self.db.execute(select(func.count()).select_from(InventoryItem))).scalar_one()
        low_stock = (await self.db.execute(
            select(func.count()).select_from(InventoryItem).where(InventoryItem.quantity < settings.LOW_STOCK_THRESHOLD)
        )).scalar_one()
        total_value = float((await self.db.execute(
            select(func.sum(InventoryItem.price * InventoryItem.quantity)).select_from(InventoryItem)
        )).scalar_one() or 0)
        categories = (await self.db.execute(
            select(func.count(func.distinct(InventoryItem.category))).select_from(InventoryItem)
        )).scalar_one()
        cat_rows = (await self.db.execute(
            select(InventoryItem.category, func.count(InventoryItem.id))
            .group_by(InventoryItem.category)
            .order_by(func.count(InventoryItem.id).desc()).limit(8)
        )).all()
        val_rows = (await self.db.execute(
            select(InventoryItem.category, func.sum(InventoryItem.price * InventoryItem.quantity))
            .group_by(InventoryItem.category)
            .order_by(func.sum(InventoryItem.price * InventoryItem.quantity).desc()).limit(8)
        )).all()
        return {
            "total_items": total,
            "low_stock_count": low_stock,
            "total_value": round(total_value, 2),
            "categories": categories,
            "category_chart": [{"name": r[0], "value": r[1]} for r in cat_rows],
            "value_chart": [{"name": r[0], "value": float(r[1] or 0)} for r in val_rows],
        }
