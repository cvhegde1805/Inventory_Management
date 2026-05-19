"""
Refresh Token repository — database queries for RefreshToken model.
"""

import uuid
from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.refresh_token import RefreshToken
from app.repositories.base_repo import BaseRepository


class TokenRepository(BaseRepository[RefreshToken]):
    """Data access layer for RefreshToken model."""

    def __init__(self, db: AsyncSession) -> None:
        super().__init__(RefreshToken, db)

    async def get_by_token(self, token: str) -> Optional[RefreshToken]:
        """Fetch refresh token record by token string."""
        result = await self.db.execute(
            select(RefreshToken).where(RefreshToken.token == token)
        )
        return result.scalar_one_or_none()

    async def create_token(
        self,
        user_id: uuid.UUID,
        token: str,
        expires_at: datetime,
    ) -> RefreshToken:
        """Persist a new refresh token."""
        refresh_token = RefreshToken(
            user_id=user_id,
            token=token,
            expires_at=expires_at,
            is_revoked=False,
            created_at=datetime.now(timezone.utc),
        )
        return await self.create(refresh_token)

    async def revoke_token(self, token: str) -> bool:
        """
        Mark a token as revoked. Returns True if token was found and revoked.
        """
        db_token = await self.get_by_token(token)
        if not db_token:
            return False
        db_token.is_revoked = True
        self.db.add(db_token)
        await self.db.flush()
        return True

    async def is_valid(self, token: str) -> bool:
        """
        Check if a refresh token is valid:
        - exists in DB
        - not revoked
        - not expired
        """
        db_token = await self.get_by_token(token)
        if not db_token:
            return False
        if db_token.is_revoked:
            return False
        expires_naive = db_token.expires_at.replace(tzinfo=None) if db_token.expires_at.tzinfo else db_token.expires_at
        now_naive = datetime.utcnow()
        if expires_naive < now_naive:
            return False
        return True
