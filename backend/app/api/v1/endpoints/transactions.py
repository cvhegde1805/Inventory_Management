"""Transaction history endpoints."""

import uuid
from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_db
from app.models.user import User
from app.repositories.transaction_repo import TransactionRepository
from app.schemas.transaction import TransactionListResponse, TransactionResponse

router = APIRouter(prefix="/transactions", tags=["Transactions"])


@router.get("", response_model=TransactionListResponse, summary="Get all recent transactions")
async def list_transactions(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    _current_user: User = Depends(get_current_user),
) -> TransactionListResponse:
    import math
    repo = TransactionRepository(db)
    items, total = await repo.get_recent(page=page, page_size=page_size)
    pages = math.ceil(total / page_size) if total > 0 else 0
    return TransactionListResponse(
        items=[TransactionResponse.model_validate(i) for i in items],
        total=total, page=page, page_size=page_size, pages=pages,
    )


@router.get("/item/{item_id}", response_model=TransactionListResponse, summary="Get transactions for a specific item")
async def list_item_transactions(
    item_id: uuid.UUID,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    _current_user: User = Depends(get_current_user),
) -> TransactionListResponse:
    import math
    repo = TransactionRepository(db)
    items, total = await repo.get_by_item(item_id=item_id, page=page, page_size=page_size)
    pages = math.ceil(total / page_size) if total > 0 else 0
    return TransactionListResponse(
        items=[TransactionResponse.model_validate(i) for i in items],
        total=total, page=page, page_size=page_size, pages=pages,
    )
