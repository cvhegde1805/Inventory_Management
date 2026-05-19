"""
Inventory CRUD endpoints.

GET    /inventory          — List with filter/sort/paginate
POST   /inventory          — Create item (admin)
GET    /inventory/{id}     — Get by ID
PUT    /inventory/{id}     — Update item (admin)
DELETE /inventory/{id}     — Delete item (admin)
"""

import uuid
from typing import Optional

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_db, require_admin
from app.models.user import User
from app.schemas.common import MessageResponse
from app.schemas.inventory import (
    InventoryFilterParams,
    InventoryItemCreate,
    InventoryItemResponse,
    InventoryItemUpdate,
    InventoryListResponse,
)
from app.services.inventory_service import InventoryService

router = APIRouter(prefix="/inventory", tags=["Inventory"])


@router.get(
    "",
    response_model=InventoryListResponse,
    status_code=status.HTTP_200_OK,
    summary="List inventory items",
    description=(
        "Returns a paginated list of inventory items. "
        "Supports filtering by category, supplier, low_stock; "
        "searching by name/sku; and sorting."
    ),
)
async def list_items(
    # Pagination
    page: int = Query(default=1, ge=1, description="Page number"),
    page_size: int = Query(default=20, ge=1, le=100, description="Items per page"),
    # Search
    search: Optional[str] = Query(
        default=None, max_length=255, description="Search by name or SKU"
    ),
    # Filters
    category: Optional[str] = Query(default=None, max_length=100),
    supplier: Optional[str] = Query(default=None, max_length=255),
    low_stock: Optional[bool] = Query(
        default=None, description="Filter items with quantity < 10"
    ),
    # Sorting
    sort_by: str = Query(
        default="created_at",
        pattern="^(name|sku|quantity|price|category|created_at|updated_at)$",
        description="Field to sort by",
    ),
    sort_order: str = Query(
        default="desc",
        pattern="^(asc|desc)$",
        description="Sort direction",
    ),
    # Auth
    db: AsyncSession = Depends(get_db),
    _current_user: User = Depends(get_current_user),
) -> InventoryListResponse:
    """List all inventory items with optional filtering, searching, and sorting."""
    filters = InventoryFilterParams(
        page=page,
        page_size=page_size,
        search=search,
        category=category,
        supplier=supplier,
        low_stock=low_stock,
        sort_by=sort_by,
        sort_order=sort_order,
    )
    service = InventoryService(db)
    return await service.get_items(filters)


@router.post(
    "",
    response_model=InventoryItemResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create inventory item",
    description="Create a new inventory item. **Admin only.**",
)
async def create_item(
    data: InventoryItemCreate,
    db: AsyncSession = Depends(get_db),
    _admin: User = Depends(require_admin),
) -> InventoryItemResponse:
    """Create a new inventory item (admin only)."""
    service = InventoryService(db)
    return await service.create_item(data)


@router.get(
    "/{item_id}",
    response_model=InventoryItemResponse,
    status_code=status.HTTP_200_OK,
    summary="Get inventory item",
    description="Retrieve a single inventory item by its UUID.",
)
async def get_item(
    item_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    _current_user: User = Depends(get_current_user),
) -> InventoryItemResponse:
    """Get a single inventory item by ID."""
    service = InventoryService(db)
    return await service.get_item(item_id)


@router.put(
    "/{item_id}",
    response_model=InventoryItemResponse,
    status_code=status.HTTP_200_OK,
    summary="Update inventory item",
    description="Partially update an inventory item. **Admin only.**",
)
async def update_item(
    item_id: uuid.UUID,
    data: InventoryItemUpdate,
    db: AsyncSession = Depends(get_db),
    _admin: User = Depends(require_admin),
) -> InventoryItemResponse:
    """Update an inventory item (admin only). All fields are optional."""
    service = InventoryService(db)
    return await service.update_item(item_id, data)


@router.delete(
    "/{item_id}",
    response_model=MessageResponse,
    status_code=status.HTTP_200_OK,
    summary="Delete inventory item",
    description="Permanently delete an inventory item. **Admin only.**",
)
async def delete_item(
    item_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    _admin: User = Depends(require_admin),
) -> MessageResponse:
    """Delete an inventory item (admin only)."""
    service = InventoryService(db)
    await service.delete_item(item_id)
    return MessageResponse(message="Item deleted successfully")
