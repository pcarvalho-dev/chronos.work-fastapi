"""
Pydantic schemas for audit endpoints.
"""

from datetime import datetime
from typing import Any, List, Optional

from pydantic import BaseModel, Field


# ============================================================================
# Audit Configuration Schemas
# ============================================================================


class AuditConfigurationResponse(BaseModel):
    """Response schema for AuditConfiguration."""

    tracked_fields: List[str] = Field(..., description="List of tracked field names")
    require_justification: bool = Field(..., description="Whether justification is required")
    is_enabled: bool = Field(..., description="Whether audit is enabled")
    updated_at: datetime = Field(..., description="Last update timestamp")

    class Config:
        from_attributes = True


class UpdateAuditConfigurationRequest(BaseModel):
    """Request schema for updating audit configuration."""

    tracked_fields: List[str] = Field(..., description="List of field names to track")
    require_justification: bool = Field(..., description="Require justification for changes")
    is_enabled: bool = Field(..., description="Enable or disable audit tracking")


class UpdateAuditConfigurationResponse(BaseModel):
    """Success response for configuration update."""

    message: str
    data: AuditConfigurationResponse


# ============================================================================
# Available Fields Schema
# ============================================================================


class AvailableFieldResponse(BaseModel):
    """Response schema for available trackable field."""

    value: str = Field(..., description="Field name")
    label: str = Field(..., description="Display name in Portuguese")


class AvailableFieldsListResponse(BaseModel):
    """Response schema for list of available fields."""

    data: List[AvailableFieldResponse]


# ============================================================================
# Movement History Schemas
# ============================================================================


class UserSummaryResponse(BaseModel):
    """Summary of user information."""

    id: int
    name: str
    email: str


class MovementHistoryResponse(BaseModel):
    """Response schema for UserMovementHistory."""

    id: int
    user: UserSummaryResponse
    field_name: str
    field_display_name: str
    old_value: Optional[Any] = None
    new_value: Optional[Any] = None
    diff: Optional[str] = None
    changed_by: UserSummaryResponse
    justification: Optional[str] = None
    ip_address: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


class MovementHistoryListResponse(BaseModel):
    """Response schema for movement history list with pagination."""

    data: List[MovementHistoryResponse]
    pagination: dict
