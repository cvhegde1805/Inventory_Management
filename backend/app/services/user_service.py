"""User management service — admin operations on users."""

import math
import uuid
from typing import Optional

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import ConflictError, ForbiddenError, NotFoundError
from app.core.security import hash_password, verify_password
from app.models.user import User
from app.repositories.user_repo import UserRepository
from app.schemas.user import UserListPaginated, UserListResponse, UserUpdateRequest


class UserService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db
        self.repo = UserRepository(db)

    async def list_users(self, page: int = 1, page_size: int = 20) -> UserListPaginated:
        total = (await self.db.execute(select(func.count()).select_from(User))).scalar_one()
        pages = math.ceil(total / page_size) if total > 0 else 0
        result = await self.db.execute(
            select(User).order_by(User.created_at.desc())
            .offset((page - 1) * page_size).limit(page_size)
        )
        users = list(result.scalars().all())
        return UserListPaginated(
            items=[UserListResponse.model_validate(u) for u in users],
            total=total, page=page, page_size=page_size, pages=pages,
        )

    async def get_user(self, user_id: uuid.UUID) -> UserListResponse:
        user = await self.repo.get_by_id(user_id)
        if not user:
            raise NotFoundError("User not found")
        return UserListResponse.model_validate(user)

    async def update_user(self, user_id: uuid.UUID, data: UserUpdateRequest) -> UserListResponse:
        user = await self.repo.get_by_id(user_id)
        if not user:
            raise NotFoundError("User not found")
        if data.email and data.email != user.email:
            if await self.repo.email_exists(data.email):
                raise ConflictError("Email already in use")
        if data.username and data.username != user.username:
            if await self.repo.username_exists(data.username):
                raise ConflictError("Username already taken")
        update_data = data.model_dump(exclude_none=True)
        user = await self.repo.update(user, update_data)
        return UserListResponse.model_validate(user)

    async def delete_user(self, user_id: uuid.UUID, current_user_id: uuid.UUID) -> None:
        if user_id == current_user_id:
            raise ForbiddenError("Cannot delete your own account")
        user = await self.repo.get_by_id(user_id)
        if not user:
            raise NotFoundError("User not found")
        await self.repo.delete(user)

    async def change_password(
        self, user_id: uuid.UUID, current_password: str, new_password: str
    ) -> None:
        user = await self.repo.get_by_id(user_id)
        if not user:
            raise NotFoundError("User not found")
        if not verify_password(current_password, user.hashed_password):
            raise ForbiddenError("Current password is incorrect")
        await self.repo.update(user, {"hashed_password": hash_password(new_password)})
