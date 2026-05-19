"""
Inventory Item repository — database queries with filtering, sorting, and pagination.
"""

import uuid
from typing import List, Optional, Tuple

from sqlalchemy import asc, desc, func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.models.inventory import InventoryItem
from app.repositories.base_repo import BaseRepository
from app.schemas.inventory import InventoryFilterParams


class InventoryRepository(BaseRepository[InventoryItem]):
    """Data access layer for InventoryItem model."""

    def __init__(self, db: AsyncSession) -> None:
        super().__init__(InventoryItem, db)

    async def get_by_sku(self, sku: str) -> Optional[InventoryItem]:
        """Fetch item by SKU."""
        result = await self.db.execute(
            select(InventoryItem).where(InventoryItem.sku == sku)
        )
        return result.scalar_one_or_none()

    async def sku_exists(self, sku: str, exclude_id: Optional[uuid.UUID] = None) -> bool:
        """
        Check if SKU is already in use.

        Args:
            sku: The SKU to check.
            exclude_id: If provided, ignore this item's ID (used on update).
        """
        query = select(InventoryItem).where(InventoryItem.sku == sku)
        if exclude_id:
            query = query.where(InventoryItem.id != exclude_id)
        result = await self.db.execute(query)
        return result.scalar_one_or_none() is not None

    async def get_filtered(
        self,
        filters: InventoryFilterParams,
    ) -> Tuple[List[InventoryItem], int]:
        """
        Fetch filtered, sorted, and paginated inventory items.

        Returns:
            Tuple of (items list, total count before pagination).
        """
        # --- Build base query ---
        query = select(InventoryItem)
        count_query = select(func.count()).select_from(InventoryItem)

        # --- Apply filters ---
        conditions = []

        if filters.search:
            # Case-insensitive search on name or SKU
            search_term = f"%{filters.search}%"
            conditions.append(
                or_(
                    InventoryItem.name.ilike(search_term),
                    InventoryItem.sku.ilike(search_term),
                )
            )

        if filters.category:
            conditions.append(
                InventoryItem.category.ilike(f"%{filters.category}%")
            )

        if filters.supplier:
            conditions.append(
                InventoryItem.supplier.ilike(f"%{filters.supplier}%")
            )

        if filters.low_stock is True:
            conditions.append(
                InventoryItem.quantity < settings.LOW_STOCK_THRESHOLD
            )

        for condition in conditions:
            query = query.where(condition)
            count_query = count_query.where(condition)

        # --- Get total count (before pagination) ---
        total_result = await self.db.execute(count_query)
        total = total_result.scalar_one()

        # --- Apply sorting ---
        sort_column = getattr(InventoryItem, filters.sort_by, InventoryItem.created_at)
        if filters.sort_order == "asc":
            query = query.order_by(asc(sort_column))
        else:
            query = query.order_by(desc(sort_column))

        # --- Apply pagination ---
        offset = (filters.page - 1) * filters.page_size
        query = query.offset(offset).limit(filters.page_size)

        # --- Execute ---
        result = await self.db.execute(query)
        items = list(result.scalars().all())

        return items, total
