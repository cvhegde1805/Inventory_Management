"""Authentication service with email verification and password reset."""

import secrets
import uuid
from datetime import datetime, timedelta, timezone

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.email import send_password_reset_email, send_verification_email
from app.core.exceptions import ConflictError, NotFoundError, UnauthorizedError, ValidationError
from app.core.logging import get_logger
from app.core.security import (
    create_access_token, create_refresh_token,
    decode_refresh_token, hash_password, verify_password,
)
from app.models.email_verification import EmailVerificationToken
from app.models.password_reset import PasswordResetToken
from app.models.user import User
from app.repositories.token_repo import TokenRepository
from app.repositories.user_repo import UserRepository
from app.schemas.auth import TokenResponse, UserRegisterRequest, UserResponse

logger = get_logger(__name__)


class AuthService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db
        self.user_repo = UserRepository(db)
        self.token_repo = TokenRepository(db)

    async def register(self, request: UserRegisterRequest) -> UserResponse:
        if await self.user_repo.email_exists(request.email):
            raise ConflictError("Email address is already registered")
        if await self.user_repo.username_exists(request.username):
            raise ConflictError("Username is already taken")

        user = User(
            email=request.email,
            username=request.username,
            hashed_password=hash_password(request.password),
            role=request.role,
            is_active=True,
            is_verified=False,
        )
        user = await self.user_repo.create(user)

        # Send verification email
        token = secrets.token_urlsafe(32)
        expires_at = datetime.now(timezone.utc) + timedelta(hours=24)
        verification = EmailVerificationToken(
            user_id=user.id,
            token=token,
            expires_at=expires_at,
            is_used=False,
            created_at=datetime.now(timezone.utc),
        )
        self.db.add(verification)
        await self.db.flush()

        await send_verification_email(user.email, user.username, token)
        logger.info("New user registered: %s (role=%s)", user.username, user.role)
        return UserResponse.model_validate(user)

    async def verify_email(self, token: str) -> bool:
        from sqlalchemy import select
        result = await self.db.execute(
            select(EmailVerificationToken).where(
                EmailVerificationToken.token == token,
                EmailVerificationToken.is_used == False,
            )
        )
        verification = result.scalar_one_or_none()

        if not verification:
            raise ValidationError("Invalid or already used verification token")

        now = datetime.now(timezone.utc)
        expires = verification.expires_at
        if expires.tzinfo is None:
            expires = expires.replace(tzinfo=timezone.utc)
        if expires < now:
            raise ValidationError("Verification token has expired")

        verification.is_used = True
        user = await self.user_repo.get_by_id(verification.user_id)
        if user:
            user.is_verified = True
            self.db.add(user)
        await self.db.flush()
        return True

    async def login(self, username: str, password: str) -> TokenResponse:
        user = await self.user_repo.get_by_username(username)
        if not user:
            user = await self.user_repo.get_by_email(username)

        if not user or not verify_password(password, user.hashed_password):
            raise UnauthorizedError("Invalid username or password")
        if not user.is_active:
            raise UnauthorizedError("Account is disabled")

        access_token = create_access_token(str(user.id), user.role)
        refresh_token = create_refresh_token(str(user.id))

        expires_at = datetime.now(timezone.utc) + timedelta(
            days=settings.REFRESH_TOKEN_EXPIRE_DAYS
        )
        await self.token_repo.create_token(
            user_id=user.id, token=refresh_token, expires_at=expires_at
        )
        logger.info("User logged in: %s", user.username)

        return TokenResponse(
            access_token=access_token,
            refresh_token=refresh_token,
            expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        )

    async def refresh(self, refresh_token: str) -> TokenResponse:
        payload = decode_refresh_token(refresh_token)
        user_id = payload.get("sub")

        if not await self.token_repo.is_valid(refresh_token):
            raise UnauthorizedError("Refresh token is invalid or has been revoked")

        user = await self.user_repo.get_by_id(uuid.UUID(user_id))
        if not user or not user.is_active:
            raise UnauthorizedError("User not found or account disabled")

        await self.token_repo.revoke_token(refresh_token)
        await self.db.flush()

        new_access_token = create_access_token(str(user.id), user.role)
        new_refresh_token = create_refresh_token(str(user.id))

        expires_at = datetime.now(timezone.utc) + timedelta(
            days=settings.REFRESH_TOKEN_EXPIRE_DAYS
        )
        await self.token_repo.create_token(
            user_id=user.id, token=new_refresh_token, expires_at=expires_at
        )
        return TokenResponse(
            access_token=new_access_token,
            refresh_token=new_refresh_token,
            expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        )

    async def logout(self, refresh_token: str) -> bool:
        return await self.token_repo.revoke_token(refresh_token)

    async def forgot_password(self, email: str) -> bool:
        user = await self.user_repo.get_by_email(email)
        if not user:
            return True  # Don't reveal if email exists

        token = secrets.token_urlsafe(32)
        expires_at = datetime.now(timezone.utc) + timedelta(hours=1)

        reset_token = PasswordResetToken(
            user_id=user.id,
            token=token,
            expires_at=expires_at,
            is_used=False,
            created_at=datetime.now(timezone.utc),
        )
        self.db.add(reset_token)
        await self.db.flush()

        await send_password_reset_email(user.email, user.username, token)
        logger.info("Password reset requested for: %s", user.email)
        return True

    async def reset_password(self, token: str, new_password: str) -> bool:
        from sqlalchemy import select
        result = await self.db.execute(
            select(PasswordResetToken).where(
                PasswordResetToken.token == token,
                PasswordResetToken.is_used == False,
            )
        )
        reset_token = result.scalar_one_or_none()

        if not reset_token:
            raise ValidationError("Invalid or already used reset token")

        now = datetime.now(timezone.utc)
        expires = reset_token.expires_at
        if expires.tzinfo is None:
            expires = expires.replace(tzinfo=timezone.utc)
        if expires < now:
            raise ValidationError("Reset token has expired")

        user = await self.user_repo.get_by_id(reset_token.user_id)
        if not user:
            raise NotFoundError("User not found")

        user.hashed_password = hash_password(new_password)
        self.db.add(user)
        reset_token.is_used = True
        self.db.add(reset_token)
        await self.db.flush()

        logger.info("Password reset successful for: %s", user.email)
        return True