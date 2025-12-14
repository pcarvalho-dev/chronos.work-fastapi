"""
Invitation model - Employee invitation system.
Managers create invitations that employees use to register.
"""

from datetime import datetime
from typing import TYPE_CHECKING, Optional

from sqlalchemy import Boolean, DateTime, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func

from app.database import Base

if TYPE_CHECKING:
    from app.models.company import Company
    from app.models.user import User


class Invitation(Base):
    """Invitation entity for employee registration."""

    __tablename__ = "invitation"

    # Primary Key
    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    # Invitation Details
    code: Mapped[str] = mapped_column(String, unique=True, nullable=False, index=True)
    email: Mapped[str] = mapped_column(String, nullable=False)
    name: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    position: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    department: Mapped[Optional[str]] = mapped_column(String, nullable=True)

    # Status
    is_used: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    used_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    expires_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    # Foreign Keys
    company_id: Mapped[int] = mapped_column(
        ForeignKey("company.id", ondelete="CASCADE"), nullable=False, index=True
    )
    created_by_id: Mapped[int] = mapped_column(
        ForeignKey("user.id", ondelete="CASCADE"), nullable=False
    )
    used_by_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("user.id", ondelete="SET NULL"), nullable=True
    )

    # Relationships
    company: Mapped["Company"] = relationship(
        "Company", back_populates="invitations", lazy="selectin"
    )
    created_by: Mapped["User"] = relationship(
        "User",
        back_populates="created_invitations",
        foreign_keys=[created_by_id],
        lazy="selectin",
    )
    used_by: Mapped[Optional["User"]] = relationship(
        "User",
        back_populates="invitation",
        foreign_keys=[used_by_id],
        lazy="selectin",
    )

    def __repr__(self) -> str:
        return f"<Invitation(id={self.id}, code={self.code}, email={self.email}, is_used={self.is_used})>"
