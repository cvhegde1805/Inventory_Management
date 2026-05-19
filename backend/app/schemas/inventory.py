"""
Pydantic schemas for inventory endpoints.
"""

import uuid
from datetime import datetime
from decimal import Decimal
from typing import List, Optional

from pydantic import BaseModel, Field


class InventoryItemCreate(BaseModel):
    """Payload for POST /inventory."""

    name: str = Field(min_length=1, max_length=255)
    sku: str = Field(min_length=1, max_length=100)
    description: Optional[str] = Field(default=None, max_length=5000)
    quantity: int = Field(ge=0, default=0)
    price: Decimal = Field(ge=0, default=Decimal("0.00"))
    category: str = Field(min_length=1, max_length=100)
    supplier: Optional[str] = Field(default=None, max_length=255)


class InventoryItemUpdate(BaseModel):
    """Payload for PUT /inventory/{id}. All fields optional (partial update)."""

    name: Optional[str] = Field(default=None, min_length=1, max_length=255)
    sku: Optional[str] = Field(default=None, min_length=1, max_length=100)
    description: Optional[str] = Field(default=None, max_length=5000)
    quantity: Optional[int] = Field(default=None, ge=0)
    price: Optional[Decimal] = Field(default=None, ge=0)
    category: Optional[str] = Field(default=None, min_length=1, max_length=100)
    supplier: Optional[str] = Field(default=None, max_length=255)


class InventoryItemResponse(BaseModel):
    """Full inventory item representation returned from API."""

    id: uuid.UUID
    name: str
    sku: str
    description: Optional[str]
    quantity: int
    price: Decimal
    category: str
    supplier: Optional[str]
    created_at: datetime
    updated_at: datetime
    is_low_stock: bool = False

    model_config = {"from_attributes": True}


class InventoryListResponse(BaseModel):
    """Paginated inventory list response."""

    items: List[InventoryItemResponse]
    total: int
    page: int
    page_size: int
    pages: int


class InventoryFilterParams(BaseModel):
    """Query parameters for inventory list endpoint."""

    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=20, ge=1, le=100)
    search: Optional[str] = Field(default=None, max_length=255)
    category: Optional[str] = Field(default=None, max_length=100)
    supplier: Optional[str] = Field(default=None, max_length=255)
    low_stock: Optional[bool] = None
    sort_by: str = Field(
        default="created_at",
        pattern="^(name|sku|quantity|price|category|created_at|updated_at)$",
    )
    sort_order: str = Field(default="desc", pattern="^(asc|desc)$")
