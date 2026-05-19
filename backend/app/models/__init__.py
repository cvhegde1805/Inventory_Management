"""
Import all models here so Alembic's env.py can detect them for autogenerate.
"""

from app.models.inventory import InventoryItem  # noqa: F401
from app.models.refresh_token import RefreshToken  # noqa: F401
from app.models.user import User, UserRole  # noqa: F401

__all__ = ["User", "UserRole", "InventoryItem", "RefreshToken"]
