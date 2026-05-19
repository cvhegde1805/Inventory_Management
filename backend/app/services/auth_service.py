"""
Authentication service — business logic for user registration, login, token management.
"""

import uuid
from datetime import datetime, timedelta, timezone

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.exceptions import ConflictError, UnauthorizedError
from app.core.logging import get_logger
from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_refresh_token,
    hash_password,
    verify_password,
)
from app.models.user import User
from app.repositories.token_repo import TokenRepository
from app.repositories.user_repo import UserRepository
from app.schemas.auth import (
    TokenResponse,
    UserRegisterRequest,
    UserResponse,
)

logger = get_logger(__name__)


class AuthService:
    """Handles all authentication business logic."""

    def __init__(self, db: AsyncSession) -> None:
        self.db = db
        self.user_repo = UserRepository(db)
        self.token_repo = TokenRepository(db)

    async def register(self, request: UserRegisterRequest) -> UserResponse:
        """
        Register a new user.

        Raises:
            ConflictError: If email or username is already taken.
        """
        # Check uniqueness
        if await self.user_repo.email_exists(request.email):
            raise ConflictError("Email address is already registered")

        if await self.user_repo.username_exists(request.username):
            raise ConflictError("Username is already taken")

        # Create user with hashed password
        user = User(
            email=request.email,
            username=request.username,
            hashed_password=hash_password(request.password),
            role=request.role,
            is_active=True,
        )
        user = await self.user_repo.create(user)
        logger.info("New user registered: %s (role=%s)", user.username, user.role)

        return UserResponse.model_validate(user)

    async def login(self, username: str, password: str) -> TokenResponse:
        """
        Authenticate user and return JWT tokens.

        Raises:
            UnauthorizedError: If credentials are invalid or user is inactive.
        """
        # Look up by username (supports username login)
        user = await self.user_repo.get_by_username(username)
        if not user:
            # Also try by email to support email login
            user = await self.user_repo.get_by_email(username)

        if not user or not verify_password(password, user.hashed_password):
            raise UnauthorizedError("Invalid username or password")

        if not user.is_active:
            raise UnauthorizedError("Account is disabled. Please contact support.")

        # Generate tokens
        access_token = create_access_token(str(user.id), user.role)
        refresh_token = create_refresh_token(str(user.id))

        # Persist refresh token
        expires_at = datetime.now(timezone.utc) + timedelta(
            days=settings.REFRESH_TOKEN_EXPIRE_DAYS
        )
        await self.token_repo.create_token(
            user_id=user.id,
            token=refresh_token,
            expires_at=expires_at,
        )

        logger.info("User logged in: %s", user.username)

        return TokenResponse(
            access_token=access_token,
            refresh_token=refresh_token,
            expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        )

    async def refresh(self, refresh_token: str) -> TokenResponse:
        """
        Exchange a valid refresh token for new access + refresh tokens.

        Implements token rotation: old refresh token is revoked, new one issued.

        Raises:
            UnauthorizedError: If the token is invalid, expired, or already revoked.
        """
        # Validate token signature and type
        payload = decode_refresh_token(refresh_token)
        user_id = payload.get("sub")

        # Check DB validity (not revoked, not expired)
        if not await self.token_repo.is_valid(refresh_token):
            raise UnauthorizedError("Refresh token is invalid or has been revoked")

        # Load user
        user = await self.user_repo.get_by_id(uuid.UUID(user_id))
        if not user or not user.is_active:
            raise UnauthorizedError("User not found or account disabled")

        # Rotate: revoke old token and flush immediately
        await self.token_repo.revoke_token(refresh_token)
        await self.db.flush()  # Ensure revocation is written before new token insert

        # Issue new tokens
        new_access_token = create_access_token(str(user.id), user.role)
        new_refresh_token = create_refresh_token(str(user.id))

        expires_at = datetime.now(timezone.utc) + timedelta(
            days=settings.REFRESH_TOKEN_EXPIRE_DAYS
        )
        await self.token_repo.create_token(
            user_id=user.id,
            token=new_refresh_token,
            expires_at=expires_at,
        )

        logger.info("Tokens refreshed for user: %s", user.username)

        return TokenResponse(
            access_token=new_access_token,
            refresh_token=new_refresh_token,
            expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        )

    async def logout(self, refresh_token: str) -> bool:
        """
        Revoke a refresh token (logout).

        Returns True if token was found and revoked.
        """
        revoked = await self.token_repo.revoke_token(refresh_token)
        logger.info("Logout: refresh token revoked=%s", revoked)
        return revoked
