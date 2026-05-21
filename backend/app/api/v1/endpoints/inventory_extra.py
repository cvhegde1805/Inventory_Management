"""Extra inventory endpoints — bulk import, QR code, stats."""

import csv
import io
import uuid

import qrcode
from fastapi import APIRouter, Depends, File, Query, UploadFile
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_db, require_admin, require_manager
from app.models.user import User
from app.schemas.inventory import InventoryItemCreate
from app.services.inventory_service import InventoryService

router = APIRouter(prefix="/inventory", tags=["Inventory"])


@router.post("/bulk-import", summary="Bulk import items from CSV (admin/manager)")
async def bulk_import(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(require_manager),
):
    contents = await file.read()
    text = contents.decode("utf-8")
    reader = csv.DictReader(io.StringIO(text))

    created = []
    errors = []
    service = InventoryService(db)

    for i, row in enumerate(reader):
        try:
            item = InventoryItemCreate(
                name=row["name"],
                sku=row["sku"],
                quantity=int(row.get("quantity", 0)),
                price=float(row.get("price", 0)),
                category=row["category"],
                supplier=row.get("supplier") or None,
                description=row.get("description") or None,
            )
            result = await service.create_item(item, admin)
            created.append(result.sku)
        except Exception as e:
            errors.append({"row": i + 2, "error": str(e)})

    return {
        "created_count": len(created),
        "error_count": len(errors),
        "created_skus": created,
        "errors": errors,
    }


@router.get("/{item_id}/qrcode", summary="Get QR code image for item")
async def get_qrcode(
    item_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    _current_user: User = Depends(get_current_user),
):
    item = await InventoryService(db).get_item(item_id)

    qr = qrcode.QRCode(version=1, box_size=10, border=4)
    qr.add_data(f"SKU:{item.sku}|NAME:{item.name}|ID:{item_id}")
    qr.make(fit=True)

    img = qr.make_image(fill_color="black", back_color="white")
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)

    return StreamingResponse(
        buf,
        media_type="image/png",
        headers={"Content-Disposition": f"inline; filename=qr-{item.sku}.png"},
    )


@router.get("/stats/top-stocked", summary="Top 10 most stocked items")
async def top_stocked(
    db: AsyncSession = Depends(get_db),
    _current_user: User = Depends(get_current_user),
):
    from sqlalchemy import desc, select
    from app.models.inventory import InventoryItem

    result = await db.execute(
        select(InventoryItem.name, InventoryItem.sku, InventoryItem.quantity)
        .order_by(desc(InventoryItem.quantity))
        .limit(10)
    )
    return [{"name": r[0], "sku": r[1], "quantity": r[2]} for r in result.all()]


@router.get("/stats/least-stocked", summary="Top 10 least stocked items")
async def least_stocked(
    db: AsyncSession = Depends(get_db),
    _current_user: User = Depends(get_current_user),
):
    from sqlalchemy import asc, select
    from app.models.inventory import InventoryItem

    result = await db.execute(
        select(InventoryItem.name, InventoryItem.sku, InventoryItem.quantity)
        .where(InventoryItem.quantity >= 0)
        .order_by(asc(InventoryItem.quantity))
        .limit(10)
    )
    return [{"name": r[0], "sku": r[1], "quantity": r[2]} for r in result.all()]


@router.get("/stats/stock-timeline", summary="Stock change over time")
async def stock_timeline(
    days: int = Query(default=30, ge=7, le=90),
    db: AsyncSession = Depends(get_db),
    _current_user: User = Depends(get_current_user),
):
    from datetime import datetime, timedelta, timezone
    from sqlalchemy import cast, Date, func, select
    from app.models.transaction import InventoryTransaction

    since = datetime.now(timezone.utc) - timedelta(days=days)

    result = await db.execute(
        select(
            cast(InventoryTransaction.created_at, Date).label("date"),
            func.sum(InventoryTransaction.quantity_change).label("change"),
        )
        .where(InventoryTransaction.created_at >= since)
        .group_by(cast(InventoryTransaction.created_at, Date))
        .order_by(cast(InventoryTransaction.created_at, Date))
    )
    return [{"date": str(r.date), "change": int(r.change or 0)} for r in result.all()]