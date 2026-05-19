"""
FastAPI dependency injection.

Provides:
- get_db: yields async database session
- get_current_user: extracts and validates JWT, returns User
- require_admin: asserts current user has admin role
"""

import uuid

from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import ForbiddenError, UnauthorizedError
from app.core.security import decode_access_token
from app.db.session import get_db
from app.models.user import User
from app.repositories.user_repo import UserRepository

# OAuth2 scheme — extracts Bearer token from Authorization header
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")


async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: AsyncSession = Depends(get_db),
) -> User:
    """
    Dependency: decode JWT and return the authenticated User.

    Injects the current user into any endpoint that depends on this.

    Raises:
        UnauthorizedError: Token invalid, expired, or user not found.
    """
    payload = decode_access_token(token)
    user_id_str: str = payload.get("sub", "")

    if not user_id_str:
        raise UnauthorizedError("Token missing user subject")

    try:
        user_id = uuid.UUID(user_id_str)
    except ValueError:
        raise UnauthorizedError("Token contains invalid user ID")

    user_repo = UserRepository(db)
    user = await user_repo.get_by_id(user_id)

    if not user:
        raise UnauthorizedError("User no longer exists")

    if not user.is_active:
        raise UnauthorizedError("Account is disabled")

    return user


async def require_admin(
    current_user: User = Depends(get_current_user),
) -> User:
    """
    Dependency: assert current user is an admin.

    Raises:
        ForbiddenError: If user role is not 'admin'.
    """
    if not current_user.is_admin:
        raise ForbiddenError("This action requires admin privileges")
    return current_user
