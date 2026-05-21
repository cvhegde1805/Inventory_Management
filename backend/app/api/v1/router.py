"""API v1 router."""

from fastapi import APIRouter

from app.api.v1.endpoints import (
    auth, dashboard, inventory, inventory_extra,
    transactions, users,
)
from app.api.v1.endpoints import health

api_router = APIRouter()
api_router.include_router(auth.router)
api_router.include_router(inventory.router)
api_router.include_router(inventory_extra.router)
api_router.include_router(transactions.router)
api_router.include_router(users.router)
api_router.include_router(dashboard.router)

health_router = APIRouter()
health_router.include_router(health.router)