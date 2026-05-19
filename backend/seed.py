"""
Seed script — creates default admin and viewer users directly in the database.
Run with: python seed.py (inside the backend container)
"""

import asyncio
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from app.core.security import hash_password
from app.models.user import User


DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+asyncpg://postgres:password@localhost:5432/inventory_db"
)

# Default credentials — change these after first login
ADMIN_EMAIL    = "admin@inventory.com"
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "Admin123!"

VIEWER_EMAIL    = "viewer@inventory.com"
VIEWER_USERNAME = "viewer"
VIEWER_PASSWORD = "Viewer123!"


async def seed():
    engine = create_async_engine(DATABASE_URL, echo=False)
    Session = async_sessionmaker(engine, expire_on_commit=False)

    async with Session() as session:
        # Check if admin already exists
        from sqlalchemy import select
        result = await session.execute(
            select(User).where(User.username == ADMIN_USERNAME)
        )
        existing = result.scalar_one_or_none()

        if existing:
            print(f"Admin user '{ADMIN_USERNAME}' already exists. Skipping.")
        else:
            admin = User(
                email=ADMIN_EMAIL,
                username=ADMIN_USERNAME,
                hashed_password=hash_password(ADMIN_PASSWORD),
                role="admin",
                is_active=True,
            )
            session.add(admin)
            print(f"Created admin: {ADMIN_USERNAME} / {ADMIN_PASSWORD}")

        # Check if viewer already exists
        result2 = await session.execute(
            select(User).where(User.username == VIEWER_USERNAME)
        )
        existing2 = result2.scalar_one_or_none()

        if existing2:
            print(f"Viewer user '{VIEWER_USERNAME}' already exists. Skipping.")
        else:
            viewer = User(
                email=VIEWER_EMAIL,
                username=VIEWER_USERNAME,
                hashed_password=hash_password(VIEWER_PASSWORD),
                role="viewer",
                is_active=True,
            )
            session.add(viewer)
            print(f"Created viewer: {VIEWER_USERNAME} / {VIEWER_PASSWORD}")

        await session.commit()
        print("Done.")

    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(seed())