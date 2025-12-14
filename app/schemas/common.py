"""
Common Pydantic schemas used across the application.
Includes pagination, standard responses, and shared types.
"""

from typing import Generic, List, Optional, TypeVar

from pydantic import BaseModel, Field

# Generic type for paginated responses
T = TypeVar("T")


class PaginationParams(BaseModel):
    """Query parameters for pagination."""

    page: int = Field(default=1, ge=1, description="Page number (starts at 1)")
    limit: int = Field(default=10, ge=1, le=100, description="Items per page (max 100)")


class PaginationMeta(BaseModel):
    """Pagination metadata."""

    page: int = Field(description="Current page number")
    limit: int = Field(description="Items per page")
    total: int = Field(description="Total number of items")
    pages: int = Field(description="Total number of pages")


class PaginatedResponse(BaseModel, Generic[T]):
    """Generic paginated response."""

    items: List[T] = Field(description="List of items for current page")
    pagination: PaginationMeta = Field(description="Pagination metadata")


class MessageResponse(BaseModel):
    """Standard message response."""

    message: str = Field(description="Response message")


class MessageDataResponse(BaseModel, Generic[T]):
    """Response with message and data."""

    message: str = Field(description="Response message")
    data: Optional[T] = Field(default=None, description="Response data")
