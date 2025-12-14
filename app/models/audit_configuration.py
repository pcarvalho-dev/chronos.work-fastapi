"""
AuditConfiguration model - Configures audit tracking per company.
"""

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, Column, DateTime, ForeignKey, Integer, String, Table
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func

from app.database import Base

if TYPE_CHECKING:
    from app.models.company import Company


class AuditConfiguration(Base):
    """AuditConfiguration entity for company-specific audit settings."""

    __tablename__ = "audit_configuration"

    # Primary Key
    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    # Company (one-to-one relationship)
    company_id: Mapped[int] = mapped_column(
        ForeignKey("company.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,  # One config per company
        index=True
    )

    # Tracked fields (comma-separated list)
    # Example: "salary,position,department,is_active"
    tracked_fields: Mapped[str] = mapped_column(
        String, nullable=False, default=""
    )

    # Require justification for changes
    require_justification: Mapped[bool] = mapped_column(
        Boolean, default=False, nullable=False
    )

    # Is audit enabled for this company
    is_enabled: Mapped[bool] = mapped_column(
        Boolean, default=True, nullable=False
    )

    # Timestamps
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )

    # Relationships
    company: Mapped["Company"] = relationship(
        "Company", back_populates="audit_configuration", lazy="selectin"
    )

    def __repr__(self) -> str:
        return f"<AuditConfiguration(id={self.id}, company_id={self.company_id}, is_enabled={self.is_enabled})>"

    @property
    def tracked_fields_list(self) -> list[str]:
        """Get tracked fields as a list."""
        if not self.tracked_fields:
            return []
        return [f.strip() for f in self.tracked_fields.split(",") if f.strip()]

    def set_tracked_fields_list(self, fields: list[str]) -> None:
        """Set tracked fields from a list."""
        self.tracked_fields = ",".join(fields)
