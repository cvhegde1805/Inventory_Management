"""
Seed script — creates default admin and viewer users.
Run after docker compose up with:
    docker exec -it inventory_backend python seed.py
"""

import asyncio
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from sqlalchemy import select
from app.core.security import hash_password
from app.models.user import User

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+asyncpg://postgres:password@localhost:5432/inventory_db"
)

USERS = [
    {"email": "admin@inventory.com", "username": "admin", "password": "Admin123!", "role": "admin"},
    {"email": "viewer@inventory.com", "username": "viewer", "password": "Viewer123!", "role": "viewer"},
]


async def seed():
    engine = create_async_engine(DATABASE_URL, echo=False)
    Session = async_sessionmaker(engine, expire_on_commit=False)

    async with Session() as session:
        for u in USERS:
            result = await session.execute(select(User).where(User.username == u["username"]))
            if result.scalar_one_or_none():
                print(f"  Already exists: {u['username']}")
                continue
            session.add(User(
                email=u["email"],
                username=u["username"],
                hashed_password=hash_password(u["password"]),
                role=u["role"],
                is_active=True,
            ))
            print(f"  Created: {u['username']} / {u['password']} ({u['role']})")
        await session.commit()
    await engine.dispose()
    print("Done.")


if __name__ == "__main__":
    asyncio.run(seed())