"""Import all models for Alembic autogenerate detection."""

from app.models.audit_log import AuditLog  # noqa: F401
from app.models.email_verification import EmailVerificationToken  # noqa: F401
from app.models.inventory import InventoryItem  # noqa: F401
from app.models.password_reset import PasswordResetToken  # noqa: F401
from app.models.refresh_token import RefreshToken  # noqa: F401
from app.models.transaction import InventoryTransaction, TransactionType  # noqa: F401
from app.models.user import User, UserRole  # noqa: F401

__all__ = [
    "User", "UserRole", "InventoryItem", "RefreshToken",
    "InventoryTransaction", "TransactionType", "AuditLog",
    "PasswordResetToken", "EmailVerificationToken",
]