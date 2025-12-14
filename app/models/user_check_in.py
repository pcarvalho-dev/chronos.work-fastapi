"""
UserCheckIn model - Time tracking entity.
Stores check-in/out times with GPS coordinates and photos.
"""

from datetime import datetime
from decimal import Decimal
from typing import TYPE_CHECKING, Optional

from sqlalchemy import Boolean, DateTime, ForeignKey, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func

from app.database import Base

if TYPE_CHECKING:
    from app.models.user import User


class UserCheckIn(Base):
    """UserCheckIn entity for time tracking."""

    __tablename__ = "user_check_in"

    # Primary Key
    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    # Check-in/out timestamps
    check_in: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False
    )
    check_out: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    # Photos (Cloudinary URLs)
    check_in_photo: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    check_out_photo: Mapped[Optional[str]] = mapped_column(String, nullable=True)

    # Check-in GPS coordinates
    latitude: Mapped[Optional[Decimal]] = mapped_column(
        Numeric(10, 7), nullable=True
    )  # 10 digits, 7 decimals
    longitude: Mapped[Optional[Decimal]] = mapped_column(
        Numeric(10, 7), nullable=True
    )
    check_in_location: Mapped[Optional[str]] = mapped_column(
        Text, nullable=True
    )  # Reverse geocoded address

    # Check-out GPS coordinates
    out_latitude: Mapped[Optional[Decimal]] = mapped_column(
        Numeric(10, 7), nullable=True
    )
    out_longitude: Mapped[Optional[Decimal]] = mapped_column(
        Numeric(10, 7), nullable=True
    )
    check_out_location: Mapped[Optional[str]] = mapped_column(
        Text, nullable=True
    )  # Reverse geocoded address

    # Manual time log fields
    is_manual: Mapped[bool] = mapped_column(
        Boolean, default=False, nullable=False
    )
    reason: Mapped[Optional[str]] = mapped_column(
        Text, nullable=True
    )  # Reason for manual entry

    # Approval workflow
    status: Mapped[str] = mapped_column(
        String, default="approved", nullable=False
    )  # pending_approval, approved, rejected

    approval_date: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    rejection_reason: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Foreign Keys
    user_id: Mapped[int] = mapped_column(
        ForeignKey("user.id", ondelete="CASCADE"), nullable=False, index=True
    )
    approved_by: Mapped[Optional[int]] = mapped_column(
        ForeignKey("user.id", ondelete="SET NULL"), nullable=True
    )

    # Relationships
    user: Mapped["User"] = relationship(
        "User", foreign_keys=[user_id], back_populates="check_ins", lazy="selectin"
    )
    approver: Mapped[Optional["User"]] = relationship(
        "User", foreign_keys=[approved_by], lazy="selectin"
    )

    def __repr__(self) -> str:
        return f"<UserCheckIn(id={self.id}, user_id={self.user_id}, check_in={self.check_in}, is_manual={self.is_manual})>"
