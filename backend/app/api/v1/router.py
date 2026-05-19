"""
API v1 router — aggregates all endpoint routers.
"""

from fastapi import APIRouter

from app.api.v1.endpoints import auth, health, inventory

# This router is mounted at /api/v1 in main.py
api_router = APIRouter()

# Include sub-routers
api_router.include_router(auth.router)
api_router.include_router(inventory.router)

# Health is at root level, not under /api/v1
health_router = APIRouter()
health_router.include_router(health.router)
