"""User management endpoints — admin only."""

import uuid

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_db, require_admin
from app.models.user import User
from app.schemas.common import MessageResponse
from app.schemas.user import (
    ChangePasswordRequest,
    UserListPaginated,
    UserListResponse,
    UserUpdateRequest,
)
from app.services.user_service import UserService

router = APIRouter(prefix="/users", tags=["Users"])


@router.get("", response_model=UserListPaginated, summary="List all users (admin only)")
async def list_users(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    _admin: User = Depends(require_admin),
) -> UserListPaginated:
    return await UserService(db).list_users(page=page, page_size=page_size)


@router.get("/me", response_model=UserListResponse, summary="Get current user profile")
async def get_me(current_user: User = Depends(get_current_user)) -> UserListResponse:
    return UserListResponse.model_validate(current_user)


@router.get("/{user_id}", response_model=UserListResponse, summary="Get user by ID (admin only)")
async def get_user(
    user_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    _admin: User = Depends(require_admin),
) -> UserListResponse:
    return await UserService(db).get_user(user_id)


@router.put("/{user_id}", response_model=UserListResponse, summary="Update user (admin only)")
async def update_user(
    user_id: uuid.UUID,
    data: UserUpdateRequest,
    db: AsyncSession = Depends(get_db),
    _admin: User = Depends(require_admin),
) -> UserListResponse:
    return await UserService(db).update_user(user_id, data)


@router.delete("/{user_id}", response_model=MessageResponse, summary="Delete user (admin only)")
async def delete_user(
    user_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(require_admin),
) -> MessageResponse:
    await UserService(db).delete_user(user_id, admin.id)
    return MessageResponse(message="User deleted successfully")


@router.post("/me/change-password", response_model=MessageResponse, summary="Change own password")
async def change_password(
    data: ChangePasswordRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> MessageResponse:
    await UserService(db).change_password(current_user.id, data.current_password, data.new_password)
    return MessageResponse(message="Password changed successfully")
