"""
Pagination utility for consistent pagination across endpoints.
"""

import math
from typing import TypeVar

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.sql import Select

from app.schemas.manager import PaginationMeta

T = TypeVar("T")


class PaginationParams:
    """
    Pagination parameters helper.

    Usage:
        pagination = PaginationParams(page=1, limit=10)
    """

    def __init__(self, page: int = 1, limit: int = 10, max_limit: int = 100):
        """
        Initialize pagination parameters.

        Args:
            page: Page number (1-indexed)
            limit: Items per page
            max_limit: Maximum allowed limit
        """
        self.page = max(1, page)
        self.limit = min(max(1, limit), max_limit)

    @property
    def offset(self) -> int:
        """Calculate offset for database query."""
        return (self.page - 1) * self.limit

    def get_meta(self, total: int) -> PaginationMeta:
        """
        Get pagination metadata.

        Args:
            total: Total number of items

        Returns:
            PaginationMeta with page, limit, total, and pages
        """
        return PaginationMeta(
            page=self.page,
            limit=self.limit,
            total=total,
            pages=math.ceil(total / self.limit) if total > 0 else 0,
        )


async def paginate_query(
    db: AsyncSession,
    query: Select,
    page: int = 1,
    limit: int = 10,
    max_limit: int = 100,
) -> tuple[list, PaginationMeta]:
    """
    Paginate a SQLAlchemy query.

    Args:
        db: Database session
        query: SQLAlchemy select query
        page: Page number (1-indexed)
        limit: Items per page
        max_limit: Maximum allowed limit

    Returns:
        Tuple of (items, pagination_meta)

    Example:
        query = select(User).where(User.company_id == company_id)
        users, pagination = await paginate_query(db, query, page=1, limit=10)
    """
    pagination = PaginationParams(page=page, limit=limit, max_limit=max_limit)

    # Count total items
    count_query = select(func.count()).select_from(query.subquery())
    result = await db.execute(count_query)
    total = result.scalar() or 0

    # Get paginated items
    paginated_query = query.offset(pagination.offset).limit(pagination.limit)
    result = await db.execute(paginated_query)
    items = result.scalars().all()

    # Return items and metadata
    return list(items), pagination.get_meta(total)
