"""
Inventory Item ORM model.
"""

from decimal import Decimal

from sqlalchemy import CheckConstraint, Index, Numeric, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, TimestampMixin, UUIDPrimaryKeyMixin


class InventoryItem(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """
    Inventory items table.

    Represents a physical or digital product tracked in the inventory.
    SKU must be unique across all items.
    quantity and price have CHECK constraints to prevent negative values.
    """

    __tablename__ = "inventory_items"
    __table_args__ = (
        UniqueConstraint("sku", name="uq_inventory_items_sku"),
        CheckConstraint("quantity >= 0", name="ck_inventory_items_quantity_non_negative"),
        CheckConstraint("price >= 0", name="ck_inventory_items_price_non_negative"),
        Index("ix_inventory_items_name", "name"),
        Index("ix_inventory_items_category", "category"),
        Index("ix_inventory_items_sku", "sku"),
    )

    name: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )
    sku: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )
    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )
    quantity: Mapped[int] = mapped_column(
        nullable=False,
        default=0,
        server_default="0",
    )
    price: Mapped[Decimal] = mapped_column(
        Numeric(10, 2),
        nullable=False,
        default=Decimal("0.00"),
        server_default="0.00",
    )
    category: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )
    supplier: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )

    def __repr__(self) -> str:
        return f"<InventoryItem id={self.id} sku={self.sku} qty={self.quantity}>"

    @property
    def is_low_stock(self) -> bool:
        """Returns True if quantity is below the low stock threshold."""
        return self.quantity < 10
