"""
User model - Main entity for employees and managers.
Supports comprehensive employee information with multi-tenant isolation.
"""

from datetime import date, datetime
from decimal import Decimal
from typing import TYPE_CHECKING, List, Optional

from sqlalchemy import Boolean, Date, DateTime, ForeignKey, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func

from app.database import Base

if TYPE_CHECKING:
    from app.models.company import Company
    from app.models.invitation import Invitation
    from app.models.user_check_in import UserCheckIn
    from app.models.user_movement_history import UserMovementHistory


class User(Base):
    """User entity with comprehensive employee information."""

    __tablename__ = "user"

    # Primary Key
    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    # Basic Information
    name: Mapped[str] = mapped_column(String, nullable=False)
    email: Mapped[str] = mapped_column(String, unique=True, nullable=False, index=True)
    password: Mapped[str] = mapped_column(String, nullable=False)
    profile_photo: Mapped[Optional[str]] = mapped_column(String, nullable=True)

    # Password Reset
    reset_password_token: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    reset_password_expires: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    # JWT Refresh Token
    refresh_token: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Personal Information
    cpf: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    rg: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    birth_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    gender: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    marital_status: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    phone: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    mobile_phone: Mapped[Optional[str]] = mapped_column(String, nullable=True)

    # Address Information
    address: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    address_number: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    address_complement: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    neighborhood: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    city: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    state: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    zip_code: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    country: Mapped[Optional[str]] = mapped_column(String, nullable=True)

    # Professional Information
    employee_id: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    department: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    position: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    hire_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    salary: Mapped[Optional[Decimal]] = mapped_column(
        Numeric(10, 2), nullable=True
    )  # 10 digits, 2 decimal places
    work_schedule: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    employment_type: Mapped[Optional[str]] = mapped_column(
        String, nullable=True
    )  # CLT, PJ, Intern, etc.
    direct_supervisor: Mapped[Optional[str]] = mapped_column(String, nullable=True)

    # Banking Information
    bank_name: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    bank_account: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    bank_agency: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    bank_account_type: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    pix: Mapped[Optional[str]] = mapped_column(String, nullable=True)

    # Emergency Contact
    emergency_contact_name: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    emergency_contact_phone: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    emergency_contact_relationship: Mapped[Optional[str]] = mapped_column(
        String, nullable=True
    )

    # Additional Information
    education: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Status and Role
    is_active: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    is_approved: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    role: Mapped[str] = mapped_column(
        String, default="employee", nullable=False
    )  # manager, employee, hr, admin

    # Invitation Code (for employee registration)
    invitation_code: Mapped[Optional[str]] = mapped_column(String, nullable=True)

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
    company_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("company.id", ondelete="CASCADE"), nullable=True, index=True
    )
    invitation_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("invitation.id", ondelete="SET NULL"), nullable=True
    )

    # Relationships
    company: Mapped[Optional["Company"]] = relationship(
        "Company", back_populates="users", lazy="selectin"
    )
    invitation: Mapped[Optional["Invitation"]] = relationship(
        "Invitation", back_populates="used_by", foreign_keys=[invitation_id], lazy="selectin"
    )
    created_invitations: Mapped[List["Invitation"]] = relationship(
        "Invitation", back_populates="created_by", foreign_keys="[Invitation.created_by_id]"
    )
    check_ins: Mapped[List["UserCheckIn"]] = relationship(
        "UserCheckIn", back_populates="user", foreign_keys="[UserCheckIn.user_id]"
    )
    movement_history: Mapped[List["UserMovementHistory"]] = relationship(
        "UserMovementHistory",
        back_populates="user",
        foreign_keys="[UserMovementHistory.user_id]"
    )

    def __repr__(self) -> str:
        return f"<User(id={self.id}, email={self.email}, role={self.role})>"
