"""
Database safety utilities: transaction boundaries, SQL injection prevention, pagination bounds.

- Use parameterized queries only (SQLAlchemy select/ORM or text() with bindparams).
- Never concatenate user input into raw SQL strings.
- Validate skip/limit to prevent DoS via large result sets.
"""
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

# Pagination bounds to prevent DoS (e.g. limit=999999)
PAGINATION_MAX_LIMIT = 1000
PAGINATION_MAX_OFFSET = 100_000


def clamp_pagination(skip: int, limit: int) -> tuple[int, int]:
    """Clamp skip and limit to safe bounds. Returns (skip, limit)."""
    skip = max(0, min(skip, PAGINATION_MAX_OFFSET))
    limit = max(1, min(limit, PAGINATION_MAX_LIMIT))
    return skip, limit


async def execute_safe_raw(
    session: AsyncSession,
    sql: str,
    params: dict | None = None,
):
    """
    Execute raw SQL safely using bound parameters. Prevents SQL injection.

    Use text() with :param_name placeholders; pass params dict.
    Never use f-strings or % formatting for user input in sql.

    Example:
        await execute_safe_raw(session, "SELECT * FROM users WHERE id = :id", {"id": user_id})
    """
    stmt = text(sql)
    return await session.execute(stmt, params or {})
