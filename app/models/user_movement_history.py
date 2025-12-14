"""
UserMovementHistory model - Tracks field-level changes to user data.
"""

from datetime import datetime
from typing import TYPE_CHECKING, Optional

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func

from app.database import Base

if TYPE_CHECKING:
    from app.models.company import Company
    from app.models.user import User


class UserMovementHistory(Base):
    """UserMovementHistory entity for audit trail."""

    __tablename__ = "user_movement_history"

    # Primary Key
    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    # User that was changed
    user_id: Mapped[int] = mapped_column(
        ForeignKey("user.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    # Field that was changed
    field_name: Mapped[str] = mapped_column(String, nullable=False, index=True)

    # Old value (JSON serialized)
    old_value: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # New value (JSON serialized)
    new_value: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Human-readable diff
    # Example: "Salário: R$ 3000 → R$ 3500"
    diff: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Who made the change
    changed_by_id: Mapped[int] = mapped_column(
        ForeignKey("user.id", ondelete="SET NULL"),
        nullable=False,
        index=True
    )

    # Optional justification
    justification: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Additional audit information
    ip_address: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    user_agent: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Company (for multi-tenant isolation)
    company_id: Mapped[int] = mapped_column(
        ForeignKey("company.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    # Timestamp
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    # Relationships
    user: Mapped["User"] = relationship(
        "User",
        foreign_keys=[user_id],
        back_populates="movement_history",
        lazy="selectin"
    )

    changed_by: Mapped["User"] = relationship(
        "User",
        foreign_keys=[changed_by_id],
        lazy="selectin"
    )

    company: Mapped["Company"] = relationship(
        "Company",
        lazy="selectin"
    )

    def __repr__(self) -> str:
        return f"<UserMovementHistory(id={self.id}, user_id={self.user_id}, field={self.field_name})>"
