#!/usr/bin/env python3
"""Check PostgreSQL and MongoDB connectivity. Run from project root:
    PYTHONPATH=. python scripts/check_db.py
    or: uv run python scripts/check_db.py
"""
import asyncio
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


async def main():
    from app.config import settings
    from sqlalchemy import text
    from sqlalchemy.ext.asyncio import create_async_engine
    from motor.motor_asyncio import AsyncIOMotorClient

    print("Checking database connections...")
    pg_mask = settings.postgres_url.replace(settings.postgres_password, "***")
    mongo_mask = (
        settings.mongodb_url.replace(settings.mongodb_password, "***")
        if settings.mongodb_password
        else settings.mongodb_url
    )
    print(f"  PostgreSQL: {pg_mask}")
    print(f"  MongoDB:   {mongo_mask}")
    print()

    all_ok = True

    # PostgreSQL
    try:
        engine = create_async_engine(settings.postgres_url)
        async with engine.connect() as conn:
            await conn.execute(text("SELECT 1"))
        print("PostgreSQL: OK")
    except Exception as e:
        print(f"PostgreSQL: FAILED - {e}")
        all_ok = False

    # MongoDB
    try:
        client = AsyncIOMotorClient(settings.mongodb_url)
        await client.admin.command("ping")
        print("MongoDB: OK")
    except Exception as e:
        print(f"MongoDB: FAILED - {e}")
        all_ok = False

    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
