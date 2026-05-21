"""Inventory CRUD endpoints with transaction tracking."""

import uuid
from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_db, require_admin
from app.models.user import User
from app.schemas.common import MessageResponse
from app.schemas.inventory import (
    InventoryFilterParams, InventoryItemCreate, InventoryItemResponse,
    InventoryItemUpdate, InventoryListResponse,
)
from app.services.inventory_service import InventoryService

router = APIRouter(prefix="/inventory", tags=["Inventory"])


@router.get("", response_model=InventoryListResponse)
async def list_items(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    search: Optional[str] = Query(default=None, max_length=255),
    category: Optional[str] = Query(default=None, max_length=100),
    supplier: Optional[str] = Query(default=None, max_length=255),
    low_stock: Optional[bool] = Query(default=None),
    sort_by: str = Query(default="created_at", pattern="^(name|sku|quantity|price|category|created_at|updated_at)$"),
    sort_order: str = Query(default="desc", pattern="^(asc|desc)$"),
    db: AsyncSession = Depends(get_db),
    _current_user: User = Depends(get_current_user),
) -> InventoryListResponse:
    filters = InventoryFilterParams(
        page=page, page_size=page_size, search=search,
        category=category, supplier=supplier, low_stock=low_stock,
        sort_by=sort_by, sort_order=sort_order,
    )
    return await InventoryService(db).get_items(filters)


@router.post("", response_model=InventoryItemResponse, status_code=201)
async def create_item(
    data: InventoryItemCreate,
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(require_admin),
) -> InventoryItemResponse:
    return await InventoryService(db).create_item(data, current_user=admin)


@router.get("/{item_id}", response_model=InventoryItemResponse)
async def get_item(
    item_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    _current_user: User = Depends(get_current_user),
) -> InventoryItemResponse:
    return await InventoryService(db).get_item(item_id)


@router.put("/{item_id}", response_model=InventoryItemResponse)
async def update_item(
    item_id: uuid.UUID,
    data: InventoryItemUpdate,
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(require_admin),
) -> InventoryItemResponse:
    return await InventoryService(db).update_item(item_id, data, current_user=admin)


@router.delete("/{item_id}", response_model=MessageResponse)
async def delete_item(
    item_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(require_admin),
) -> MessageResponse:
    await InventoryService(db).delete_item(item_id, current_user=admin)
    return MessageResponse(message="Item deleted successfully")
