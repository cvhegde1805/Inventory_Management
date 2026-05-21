"""Pydantic schemas for inventory transactions."""

import uuid
from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel


class TransactionResponse(BaseModel):
    id: uuid.UUID
    item_id: Optional[uuid.UUID]
    item_name: str
    item_sku: str
    transaction_type: str
    quantity_before: Optional[int]
    quantity_after: Optional[int]
    quantity_change: Optional[int]
    price_before: Optional[str]
    price_after: Optional[str]
    notes: Optional[str]
    performed_by_username: str
    created_at: datetime

    model_config = {"from_attributes": True}


class TransactionListResponse(BaseModel):
    items: List[TransactionResponse]
    total: int
    page: int
    page_size: int
    pages: int
