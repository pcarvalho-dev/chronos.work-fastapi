"""
Pydantic schemas for time tracking endpoints.
"""

from datetime import datetime
from decimal import Decimal
from typing import Optional

from pydantic import BaseModel, Field, field_validator


# ============================================================================
# Check-in/Check-out Request Schemas
# ============================================================================


class CheckInRequest(BaseModel):
    """Request schema for check-in (with photo upload via form-data)."""

    latitude: Decimal = Field(..., description="GPS latitude coordinate")
    longitude: Decimal = Field(..., description="GPS longitude coordinate")

    @field_validator("latitude")
    @classmethod
    def validate_latitude(cls, v: Decimal) -> Decimal:
        """Validate latitude is in valid range."""
        if not (-90 <= float(v) <= 90):
            raise ValueError("Latitude must be between -90 and 90")
        return v

    @field_validator("longitude")
    @classmethod
    def validate_longitude(cls, v: Decimal) -> Decimal:
        """Validate longitude is in valid range."""
        if not (-180 <= float(v) <= 180):
            raise ValueError("Longitude must be between -180 and 180")
        return v


class CheckOutRequest(BaseModel):
    """Request schema for check-out (with photo upload via form-data)."""

    latitude: Decimal = Field(..., description="GPS latitude coordinate")
    longitude: Decimal = Field(..., description="GPS longitude coordinate")

    @field_validator("latitude")
    @classmethod
    def validate_latitude(cls, v: Decimal) -> Decimal:
        """Validate latitude is in valid range."""
        if not (-90 <= float(v) <= 90):
            raise ValueError("Latitude must be between -90 and 90")
        return v

    @field_validator("longitude")
    @classmethod
    def validate_longitude(cls, v: Decimal) -> Decimal:
        """Validate longitude is in valid range."""
        if not (-180 <= float(v) <= 180):
            raise ValueError("Longitude must be between -180 and 180")
        return v


# ============================================================================
# Manual Check-in/Check-out Request Schemas
# ============================================================================


class ManualCheckInRequest(BaseModel):
    """Request schema for manual (retroactive) check-in."""

    check_in: datetime = Field(..., description="Check-in timestamp")
    reason: str = Field(..., min_length=5, max_length=500, description="Reason for manual entry")
    check_in_location: str = Field(..., min_length=3, max_length=500, description="Location description")
    latitude: Optional[Decimal] = Field(None, description="GPS latitude coordinate")
    longitude: Optional[Decimal] = Field(None, description="GPS longitude coordinate")

    @field_validator("latitude")
    @classmethod
    def validate_latitude(cls, v: Optional[Decimal]) -> Optional[Decimal]:
        """Validate latitude is in valid range."""
        if v is not None and not (-90 <= float(v) <= 90):
            raise ValueError("Latitude must be between -90 and 90")
        return v

    @field_validator("longitude")
    @classmethod
    def validate_longitude(cls, v: Optional[Decimal]) -> Optional[Decimal]:
        """Validate longitude is in valid range."""
        if v is not None and not (-180 <= float(v) <= 180):
            raise ValueError("Longitude must be between -180 and 180")
        return v


class ManualCheckOutRequest(BaseModel):
    """Request schema for manual (retroactive) check-out."""

    time_log_id: int = Field(..., description="ID of the time log entry to update")
    check_out: datetime = Field(..., description="Check-out timestamp")
    reason: str = Field(..., min_length=5, max_length=500, description="Reason for manual entry")
    check_out_location: str = Field(..., min_length=3, max_length=500, description="Location description")
    out_latitude: Optional[Decimal] = Field(None, description="GPS latitude coordinate")
    out_longitude: Optional[Decimal] = Field(None, description="GPS longitude coordinate")

    @field_validator("out_latitude")
    @classmethod
    def validate_latitude(cls, v: Optional[Decimal]) -> Optional[Decimal]:
        """Validate latitude is in valid range."""
        if v is not None and not (-90 <= float(v) <= 90):
            raise ValueError("Latitude must be between -90 and 90")
        return v

    @field_validator("out_longitude")
    @classmethod
    def validate_longitude(cls, v: Optional[Decimal]) -> Optional[Decimal]:
        """Validate longitude is in valid range."""
        if v is not None and not (-180 <= float(v) <= 180):
            raise ValueError("Longitude must be between -180 and 180")
        return v


# ============================================================================
# Approval Request Schemas
# ============================================================================


class ApproveTimeLogRequest(BaseModel):
    """Request schema for approving a manual time log entry."""

    time_log_id: int = Field(..., description="ID of the time log entry to approve")


class RejectTimeLogRequest(BaseModel):
    """Request schema for rejecting a manual time log entry."""

    time_log_id: int = Field(..., description="ID of the time log entry to reject")
    rejection_reason: str = Field(..., min_length=5, max_length=500, description="Reason for rejection")


# ============================================================================
# Response Schemas
# ============================================================================


class UserCheckInResponse(BaseModel):
    """Response schema for UserCheckIn entity."""

    id: int
    check_in: datetime
    check_out: Optional[datetime]
    check_in_photo: Optional[str]
    check_out_photo: Optional[str]
    latitude: Optional[Decimal]
    longitude: Optional[Decimal]
    check_in_location: Optional[str]
    out_latitude: Optional[Decimal]
    out_longitude: Optional[Decimal]
    check_out_location: Optional[str]
    is_manual: bool
    reason: Optional[str]
    status: str
    approval_date: Optional[datetime]
    rejection_reason: Optional[str]
    user_id: int
    approved_by: Optional[int]

    class Config:
        from_attributes = True


class UserCheckInWithUserResponse(BaseModel):
    """Response schema for UserCheckIn with user details."""

    id: int
    check_in: datetime
    check_out: Optional[datetime]
    check_in_photo: Optional[str]
    check_out_photo: Optional[str]
    latitude: Optional[Decimal]
    longitude: Optional[Decimal]
    check_in_location: Optional[str]
    out_latitude: Optional[Decimal]
    out_longitude: Optional[Decimal]
    check_out_location: Optional[str]
    is_manual: bool
    reason: Optional[str]
    status: str
    approval_date: Optional[datetime]
    rejection_reason: Optional[str]
    user_id: int
    approved_by: Optional[int]
    # User details
    user_name: Optional[str] = None
    user_email: Optional[str] = None

    class Config:
        from_attributes = True


class CheckInSuccessResponse(BaseModel):
    """Success response for check-in."""

    message: str
    checkIn: UserCheckInResponse


class CheckOutSuccessResponse(BaseModel):
    """Success response for check-out."""

    message: str
    timeLog: UserCheckInResponse


class ManualCheckInSuccessResponse(BaseModel):
    """Success response for manual check-in."""

    message: str
    checkIn: UserCheckInResponse


class ManualCheckOutSuccessResponse(BaseModel):
    """Success response for manual check-out."""

    message: str
    timeLog: UserCheckInResponse


class ApproveSuccessResponse(BaseModel):
    """Success response for approval."""

    message: str
    timeLog: UserCheckInResponse


class RejectSuccessResponse(BaseModel):
    """Success response for rejection."""

    message: str
    timeLog: UserCheckInResponse
