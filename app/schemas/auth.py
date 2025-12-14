"""
Authentication Pydantic schemas.
Request and response models for auth endpoints.
"""

from datetime import date, datetime
from decimal import Decimal
from typing import Optional

from pydantic import BaseModel, EmailStr, Field, field_validator


# Login Schemas
class LoginRequest(BaseModel):
    """Login request schema."""

    email: EmailStr = Field(description="User email address")
    password: str = Field(min_length=1, description="User password")


class TokenResponse(BaseModel):
    """JWT token response."""

    access_token: str = Field(alias="accessToken", description="Access token (15 min)")
    refresh_token: str = Field(alias="refreshToken", description="Refresh token (7 days)")
    token_type: str = Field(default="bearer", description="Token type")

    class Config:
        populate_by_name = True


# Refresh Token Schemas
class RefreshTokenRequest(BaseModel):
    """Refresh token request schema."""

    refresh_token: str = Field(
        alias="refreshToken", min_length=1, description="Refresh token"
    )

    class Config:
        populate_by_name = True


# Company Schema (nested in manager registration)
class CompanyCreate(BaseModel):
    """Company creation schema."""

    name: str = Field(min_length=2, description="Company name")
    cnpj: str = Field(pattern=r"^\d{14}$", description="CNPJ (14 digits)")
    corporate_name: Optional[str] = Field(default=None, description="Corporate name")
    email: Optional[EmailStr] = Field(default=None, description="Company email")
    phone: Optional[str] = Field(default=None, description="Company phone")
    website: Optional[str] = Field(default=None, description="Company website URL")

    # Address
    address: Optional[str] = None
    address_number: Optional[str] = None
    address_complement: Optional[str] = None
    neighborhood: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = Field(default=None, min_length=2, max_length=2)
    zip_code: Optional[str] = Field(default=None, pattern=r"^\d{8}$")
    country: Optional[str] = Field(default="Brasil")

    description: Optional[str] = None


# Manager Registration Schema
class ManagerRegisterRequest(BaseModel):
    """Manager registration with company creation."""

    # Manager basic info
    name: str = Field(min_length=3, description="Manager name")
    email: EmailStr = Field(description="Manager email")
    password: str = Field(
        min_length=8,
        pattern=r"^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[@$!%*?&])[A-Za-z\d@$!%*?&]",
        description="Password (min 8 chars, uppercase, lowercase, number, special char)",
    )

    # Company data
    company: CompanyCreate = Field(description="Company information")

    # Optional manager personal info
    cpf: Optional[str] = Field(default=None, pattern=r"^\d{11}$")
    rg: Optional[str] = None
    birth_date: Optional[date] = None
    gender: Optional[str] = Field(
        default=None, pattern=r"^(Masculino|Feminino|Outro|Prefiro não informar)$"
    )
    marital_status: Optional[str] = Field(
        default=None,
        pattern=r"^(Solteiro\(a\)|Casado\(a\)|Divorciado\(a\)|Viúvo\(a\)|União Estável)$",
    )
    phone: Optional[str] = None
    mobile_phone: Optional[str] = None

    # Manager address
    address: Optional[str] = None
    address_number: Optional[str] = None
    address_complement: Optional[str] = None
    neighborhood: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = Field(default=None, min_length=2, max_length=2)
    zip_code: Optional[str] = Field(default=None, pattern=r"^\d{8}$")
    country: Optional[str] = Field(default="Brasil")

    # Banking info
    bank_name: Optional[str] = None
    bank_account: Optional[str] = None
    bank_agency: Optional[str] = None
    bank_account_type: Optional[str] = Field(
        default=None, pattern=r"^(Corrente|Poupança|Salário)$"
    )
    pix: Optional[str] = None

    # Emergency contact
    emergency_contact_name: Optional[str] = None
    emergency_contact_phone: Optional[str] = None
    emergency_contact_relationship: Optional[str] = None

    # Additional info
    education: Optional[str] = Field(
        default=None,
        pattern=r"^(Fundamental|Médio|Superior|Pós-graduação|Mestrado|Doutorado)$",
    )
    notes: Optional[str] = None


# Employee Registration Schema
class EmployeeRegisterRequest(BaseModel):
    """Employee registration with invitation code."""

    # Required fields
    name: str = Field(min_length=3, description="Employee name")
    email: EmailStr = Field(description="Employee email")
    password: str = Field(
        min_length=8,
        pattern=r"^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[@$!%*?&])[A-Za-z\d@$!%*?&]",
        description="Password (min 8 chars, uppercase, lowercase, number, special char)",
    )
    invitation_code: str = Field(
        alias="invitationCode", min_length=1, description="Invitation code"
    )

    # Optional personal info
    cpf: Optional[str] = Field(default=None, pattern=r"^\d{11}$")
    rg: Optional[str] = None
    birth_date: Optional[date] = None
    gender: Optional[str] = None
    marital_status: Optional[str] = None
    phone: Optional[str] = None
    mobile_phone: Optional[str] = None

    # Address
    address: Optional[str] = None
    address_number: Optional[str] = None
    address_complement: Optional[str] = None
    neighborhood: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    zip_code: Optional[str] = None
    country: Optional[str] = Field(default="Brasil")

    # Banking
    bank_name: Optional[str] = None
    bank_account: Optional[str] = None
    bank_agency: Optional[str] = None
    bank_account_type: Optional[str] = None
    pix: Optional[str] = None

    # Emergency contact
    emergency_contact_name: Optional[str] = None
    emergency_contact_phone: Optional[str] = None
    emergency_contact_relationship: Optional[str] = None

    # Additional
    education: Optional[str] = None
    notes: Optional[str] = None

    class Config:
        populate_by_name = True


# User Response Schema
class UserResponse(BaseModel):
    """User response schema (excludes sensitive fields)."""

    id: int
    name: str
    email: str
    profile_photo: Optional[str] = None
    role: str
    is_active: bool
    is_approved: bool
    company_id: Optional[int] = None
    created_at: datetime
    updated_at: datetime

    # Optional personal fields
    cpf: Optional[str] = None
    rg: Optional[str] = None
    birth_date: Optional[date] = None
    gender: Optional[str] = None
    marital_status: Optional[str] = None
    phone: Optional[str] = None
    mobile_phone: Optional[str] = None

    # Address
    address: Optional[str] = None
    address_number: Optional[str] = None
    address_complement: Optional[str] = None
    neighborhood: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    zip_code: Optional[str] = None
    country: Optional[str] = None

    # Professional
    employee_id: Optional[str] = None
    department: Optional[str] = None
    position: Optional[str] = None
    hire_date: Optional[date] = None
    salary: Optional[Decimal] = None
    work_schedule: Optional[str] = None
    employment_type: Optional[str] = None
    direct_supervisor: Optional[str] = None

    # Banking
    bank_name: Optional[str] = None
    bank_account: Optional[str] = None
    bank_agency: Optional[str] = None
    bank_account_type: Optional[str] = None
    pix: Optional[str] = None

    # Emergency
    emergency_contact_name: Optional[str] = None
    emergency_contact_phone: Optional[str] = None
    emergency_contact_relationship: Optional[str] = None

    # Additional
    education: Optional[str] = None
    notes: Optional[str] = None

    class Config:
        from_attributes = True


# Login Response
class LoginResponse(BaseModel):
    """Login response with user data and tokens."""

    user: UserResponse
    access_token: str = Field(alias="accessToken")
    refresh_token: str = Field(alias="refreshToken")

    class Config:
        populate_by_name = True


# Password Reset Schemas
class ForgotPasswordRequest(BaseModel):
    """Forgot password request."""

    email: EmailStr = Field(description="User email address")


class ResetPasswordRequest(BaseModel):
    """Reset password request."""

    token: str = Field(min_length=1, description="Password reset token")
    new_password: str = Field(
        alias="newPassword",
        min_length=8,
        pattern=r"^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[@$!%*?&])[A-Za-z\d@$!%*?&]",
        description="New password",
    )

    class Config:
        populate_by_name = True


# Update Profile Schema
class UpdateProfileRequest(BaseModel):
    """Update user profile request."""

    name: Optional[str] = Field(default=None, min_length=3)
    cpf: Optional[str] = Field(default=None, pattern=r"^\d{11}$")
    rg: Optional[str] = None
    birth_date: Optional[date] = None
    gender: Optional[str] = None
    marital_status: Optional[str] = None
    phone: Optional[str] = None
    mobile_phone: Optional[str] = None

    # Address
    address: Optional[str] = None
    address_number: Optional[str] = None
    address_complement: Optional[str] = None
    neighborhood: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    zip_code: Optional[str] = None
    country: Optional[str] = None

    # Professional
    employee_id: Optional[str] = None
    department: Optional[str] = None
    position: Optional[str] = None
    hire_date: Optional[date] = None
    salary: Optional[Decimal] = None
    work_schedule: Optional[str] = None
    employment_type: Optional[str] = None
    direct_supervisor: Optional[str] = None

    # Banking
    bank_name: Optional[str] = None
    bank_account: Optional[str] = None
    bank_agency: Optional[str] = None
    bank_account_type: Optional[str] = None
    pix: Optional[str] = None

    # Emergency
    emergency_contact_name: Optional[str] = None
    emergency_contact_phone: Optional[str] = None
    emergency_contact_relationship: Optional[str] = None

    # Additional
    education: Optional[str] = None
    notes: Optional[str] = None
