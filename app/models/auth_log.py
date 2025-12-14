"""
AuthLog model - Tracks authentication attempts for security monitoring.
"""

from datetime import datetime
from typing import TYPE_CHECKING, Optional

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func

from app.database import Base

if TYPE_CHECKING:
    from app.models.company import Company
    from app.models.user import User


class AuthLog(Base):
    """AuthLog entity for tracking authentication attempts."""

    __tablename__ = "auth_log"

    # Primary Key
    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    # Event details
    event_type: Mapped[str] = mapped_column(
        String, nullable=False, index=True
    )  # login, logout, register, password_reset, etc.
    success: Mapped[bool] = mapped_column(Boolean, nullable=False, index=True)

    # User info (nullable for failed attempts with invalid email)
    user_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("user.id", ondelete="SET NULL"), nullable=True, index=True
    )
    email: Mapped[str] = mapped_column(
        String, nullable=False, index=True
    )  # Always store attempted email

    # Request details
    ip_address: Mapped[Optional[str]] = mapped_column(String, nullable=True, index=True)
    user_agent: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    request_id: Mapped[Optional[str]] = mapped_column(String, nullable=True, index=True)

    # Failure details
    failure_reason: Mapped[Optional[str]] = mapped_column(
        Text, nullable=True
    )  # e.g., "Invalid password", "User not found", etc.

    # Company (for multi-tenant isolation, nullable for failed attempts)
    company_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("company.id", ondelete="CASCADE"), nullable=True, index=True
    )

    # Timestamp
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False, index=True
    )

    # Relationships
    user: Mapped[Optional["User"]] = relationship("User", lazy="selectin")
    company: Mapped[Optional["Company"]] = relationship("Company", lazy="selectin")

    def __repr__(self) -> str:
        return f"<AuthLog(id={self.id}, event={self.event_type}, success={self.success}, email={self.email})>"
