"""
Pydantic schemas for manager endpoints.
"""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, EmailStr, Field


# ============================================================================
# Company Schemas
# ============================================================================


class CompanyResponse(BaseModel):
    """Response schema for Company entity."""

    id: int
    name: str
    cnpj: str
    address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    zip_code: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    website: Optional[str] = None
    industry: Optional[str] = None
    size: Optional[str] = None
    description: Optional[str] = None
    logo_url: Optional[str] = None
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class UpdateCompanyRequest(BaseModel):
    """Request schema for updating company information."""

    name: Optional[str] = Field(None, min_length=2, max_length=200)
    cnpj: Optional[str] = Field(None, min_length=14, max_length=18)
    address: Optional[str] = Field(None, max_length=500)
    city: Optional[str] = Field(None, max_length=100)
    state: Optional[str] = Field(None, max_length=2)
    zip_code: Optional[str] = Field(None, max_length=10)
    phone: Optional[str] = Field(None, max_length=20)
    email: Optional[EmailStr] = None
    website: Optional[str] = Field(None, max_length=200)
    industry: Optional[str] = Field(None, max_length=100)
    size: Optional[str] = Field(None, max_length=50)
    description: Optional[str] = Field(None, max_length=1000)
    logo_url: Optional[str] = Field(None, max_length=500)


class CompanySuccessResponse(BaseModel):
    """Success response for company update."""

    message: str
    company: CompanyResponse


# ============================================================================
# Invitation Schemas
# ============================================================================


class CreateInvitationRequest(BaseModel):
    """Request schema for creating an employee invitation."""

    email: EmailStr = Field(..., description="Employee email address")
    name: Optional[str] = Field(None, max_length=200, description="Employee name")
    position: Optional[str] = Field(None, max_length=100, description="Job position")
    department: Optional[str] = Field(None, max_length=100, description="Department")
    expires_at: Optional[datetime] = Field(None, description="Expiration date (defaults to 7 days)")


class InvitationResponse(BaseModel):
    """Response schema for Invitation entity."""

    id: int
    code: str
    email: str
    name: Optional[str]
    position: Optional[str]
    department: Optional[str]
    is_active: bool
    is_used: bool
    expires_at: datetime
    created_at: datetime
    company_id: int
    created_by_id: int

    class Config:
        from_attributes = True


class CreateInvitationSuccessResponse(BaseModel):
    """Success response for creating invitation."""

    message: str
    invitation: InvitationResponse


class PaginationMeta(BaseModel):
    """Pagination metadata."""

    page: int
    limit: int
    total: int
    pages: int


class InvitationsListResponse(BaseModel):
    """Response schema for invitations list with pagination."""

    invitations: list[InvitationResponse]
    pagination: PaginationMeta


# ============================================================================
# Employee Management Schemas
# ============================================================================


class EmployeeResponse(BaseModel):
    """Response schema for employee (User without sensitive data)."""

    id: int
    name: str
    email: str
    cpf: Optional[str] = None
    rg: Optional[str] = None
    birth_date: Optional[datetime] = None
    phone: Optional[str] = None
    mobile_phone: Optional[str] = None
    address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    zip_code: Optional[str] = None
    position: Optional[str] = None
    department: Optional[str] = None
    admission_date: Optional[datetime] = None
    salary: Optional[str] = None
    work_schedule: Optional[str] = None
    is_active: bool
    is_approved: bool
    role: str
    company_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class EmployeesListResponse(BaseModel):
    """Response schema for employees list with pagination."""

    employees: list[EmployeeResponse]
    pagination: PaginationMeta


class ApproveEmployeeRequest(BaseModel):
    """Request schema for approving/rejecting an employee."""

    user_id: int = Field(..., description="Employee user ID")
    approved: bool = Field(..., description="True to approve, False to reject")
    notes: Optional[str] = Field(None, max_length=1000, description="Notes about the decision")


class ApproveEmployeeSuccessResponse(BaseModel):
    """Success response for employee approval."""

    message: str
    employee: dict  # Minimal employee info (id, name, email, isApproved, isActive)
