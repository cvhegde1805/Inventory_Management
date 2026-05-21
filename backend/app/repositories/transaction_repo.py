"""Repository for inventory transactions."""

import math
import uuid
from datetime import datetime, timezone
from typing import List, Optional, Tuple

from sqlalchemy import desc, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.transaction import InventoryTransaction, TransactionType
from app.repositories.base_repo import BaseRepository


class TransactionRepository(BaseRepository[InventoryTransaction]):
    def __init__(self, db: AsyncSession) -> None:
        super().__init__(InventoryTransaction, db)

    async def create_transaction(
        self,
        item_id: Optional[uuid.UUID],
        item_name: str,
        item_sku: str,
        transaction_type: TransactionType,
        performed_by_id: Optional[uuid.UUID],
        performed_by_username: str,
        quantity_before: Optional[int] = None,
        quantity_after: Optional[int] = None,
        price_before: Optional[str] = None,
        price_after: Optional[str] = None,
        notes: Optional[str] = None,
    ) -> InventoryTransaction:
        quantity_change = None
        if quantity_before is not None and quantity_after is not None:
            quantity_change = quantity_after - quantity_before

        tx = InventoryTransaction(
            item_id=item_id,
            item_name=item_name,
            item_sku=item_sku,
            transaction_type=transaction_type.value,
            quantity_before=quantity_before,
            quantity_after=quantity_after,
            quantity_change=quantity_change,
            price_before=price_before,
            price_after=price_after,
            notes=notes,
            performed_by_id=performed_by_id,
            performed_by_username=performed_by_username,
            created_at=datetime.now(timezone.utc),
        )
        return await self.create(tx)

    async def get_by_item(
        self,
        item_id: uuid.UUID,
        page: int = 1,
        page_size: int = 20,
    ) -> Tuple[List[InventoryTransaction], int]:
        count_q = select(func.count()).select_from(InventoryTransaction).where(
            InventoryTransaction.item_id == item_id
        )
        total = (await self.db.execute(count_q)).scalar_one()

        q = (
            select(InventoryTransaction)
            .where(InventoryTransaction.item_id == item_id)
            .order_by(desc(InventoryTransaction.created_at))
            .offset((page - 1) * page_size)
            .limit(page_size)
        )
        result = await self.db.execute(q)
        return list(result.scalars().all()), total

    async def get_recent(
        self, page: int = 1, page_size: int = 20
    ) -> Tuple[List[InventoryTransaction], int]:
        count_q = select(func.count()).select_from(InventoryTransaction)
        total = (await self.db.execute(count_q)).scalar_one()

        q = (
            select(InventoryTransaction)
            .order_by(desc(InventoryTransaction.created_at))
            .offset((page - 1) * page_size)
            .limit(page_size)
        )
        result = await self.db.execute(q)
        return list(result.scalars().all()), total
