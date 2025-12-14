"""
Authentication API routes.
Handles login, registration, token refresh, password reset, and profile management.
"""

import uuid
from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, File, HTTPException, Request, UploadFile, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import BadRequestException, CredentialsException
from app.core.rate_limit import limiter, RATE_LIMITS
from app.core.security import hash_password, verify_password
from app.database import get_db
from app.dependencies import get_current_user
from app.models.company import Company
from app.models.invitation import Invitation
from app.models.user import User
from app.services.cloudinary_service import CloudinaryService
from app.schemas.auth import (
    EmployeeRegisterRequest,
    ForgotPasswordRequest,
    LoginRequest,
    LoginResponse,
    ManagerRegisterRequest,
    RefreshTokenRequest,
    ResetPasswordRequest,
    TokenResponse,
    UpdateProfileRequest,
    UserResponse,
)
from app.services.jwt_service import JwtService

router = APIRouter()


@router.post("/register-manager", response_model=LoginResponse, status_code=status.HTTP_201_CREATED)
@limiter.limit(RATE_LIMITS["register"])
async def register_manager(
    http_request: Request,
    request: ManagerRegisterRequest,
    db: AsyncSession = Depends(get_db),
):
    """
    Register manager and create company.

    Creates a new company and manager user in a single transaction.
    Manager is auto-approved and can start using the system immediately.

    Args:
        request: Manager and company registration data
        db: Database session

    Returns:
        User data, company data, and JWT tokens

    Raises:
        HTTPException 400: Email or CNPJ already in use
    """
    # Check if email already exists
    result = await db.execute(select(User).where(User.email == request.email))
    existing_user = result.scalar_one_or_none()

    if existing_user:
        raise BadRequestException(detail="Email já está em uso")

    # Check if CNPJ already exists
    result = await db.execute(select(Company).where(Company.cnpj == request.company.cnpj))
    existing_company = result.scalar_one_or_none()

    if existing_company:
        raise BadRequestException(detail="CNPJ já está em uso")

    try:
        # Create company
        new_company = Company(
            name=request.company.name,
            cnpj=request.company.cnpj,
            corporate_name=request.company.corporate_name,
            email=request.company.email,
            phone=request.company.phone,
            website=request.company.website,
            address=request.company.address,
            address_number=request.company.address_number,
            address_complement=request.company.address_complement,
            neighborhood=request.company.neighborhood,
            city=request.company.city,
            state=request.company.state,
            zip_code=request.company.zip_code,
            country=request.company.country,
            description=request.company.description,
            is_active=True,
        )
        db.add(new_company)
        await db.flush()  # Get company ID

        # Hash password
        hashed_password = hash_password(request.password)

        # Create manager user
        new_manager = User(
            name=request.name,
            email=request.email,
            password=hashed_password,
            role="manager",
            company_id=new_company.id,
            is_active=True,  # Manager is immediately active
            is_approved=True,  # Manager is auto-approved
            # Optional personal info
            cpf=request.cpf,
            rg=request.rg,
            birth_date=request.birth_date,
            gender=request.gender,
            marital_status=request.marital_status,
            phone=request.phone,
            mobile_phone=request.mobile_phone,
            # Address
            address=request.address,
            address_number=request.address_number,
            address_complement=request.address_complement,
            neighborhood=request.neighborhood,
            city=request.city,
            state=request.state,
            zip_code=request.zip_code,
            country=request.country,
            # Banking
            bank_name=request.bank_name,
            bank_account=request.bank_account,
            bank_agency=request.bank_agency,
            bank_account_type=request.bank_account_type,
            pix=request.pix,
            # Emergency contact
            emergency_contact_name=request.emergency_contact_name,
            emergency_contact_phone=request.emergency_contact_phone,
            emergency_contact_relationship=request.emergency_contact_relationship,
            # Additional
            education=request.education,
            notes=request.notes,
        )
        db.add(new_manager)
        await db.flush()  # Get manager ID

        # Generate JWT tokens
        tokens = JwtService.generate_tokens(new_manager.id, new_manager.email)

        # Save refresh token
        new_manager.refresh_token = tokens["refreshToken"]

        # Commit transaction
        await db.commit()
        await db.refresh(new_manager)
        await db.refresh(new_company)

        # TODO: Send welcome email (Phase 2)
        # await email_service.send_welcome_email(new_manager.email, new_manager.name)

        # Return user data and tokens
        return LoginResponse(
            user=UserResponse.model_validate(new_manager),
            accessToken=tokens["accessToken"],
            refreshToken=tokens["refreshToken"],
        )

    except Exception as e:
        await db.rollback()
        print(f"Manager registration error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Erro interno do servidor",
        )


@router.post("/register-employee", status_code=status.HTTP_201_CREATED)
@limiter.limit(RATE_LIMITS["register"])
async def register_employee(
    http_request: Request,
    request: EmployeeRegisterRequest,
    db: AsyncSession = Depends(get_db),
):
    """
    Register employee with invitation code.

    Creates a new employee user using a valid invitation code.
    Employee requires manager approval before accessing the system.

    Args:
        request: Employee registration data with invitation code
        db: Database session

    Returns:
        User data and approval status message

    Raises:
        HTTPException 400: Invalid invitation code, email mismatch, or user already exists
    """
    # Check if user already exists
    result = await db.execute(select(User).where(User.email == request.email))
    existing_user = result.scalar_one_or_none()

    if existing_user:
        raise BadRequestException(detail="Usuário com este email já existe")

    # Validate invitation code
    result = await db.execute(
        select(Invitation)
        .where(
            Invitation.code == request.invitation_code,
            Invitation.is_active == True,
            Invitation.is_used == False,
        )
    )
    invitation = result.scalar_one_or_none()

    if not invitation:
        raise BadRequestException(detail="Código de convite inválido ou expirado")

    # Check if invitation is expired
    if invitation.expires_at and invitation.expires_at < datetime.utcnow():
        raise BadRequestException(detail="Código de convite expirado")

    # Check if invitation email matches
    if invitation.email != request.email:
        raise BadRequestException(detail="Email não corresponde ao convite")

    try:
        # Hash password
        hashed_password = hash_password(request.password)

        # Create employee user
        new_employee = User(
            name=request.name,
            email=request.email,
            password=hashed_password,
            role="employee",
            company_id=invitation.company_id,
            invitation_id=invitation.id,
            invitation_code=request.invitation_code,
            is_active=False,  # Needs manager approval
            is_approved=False,  # Needs manager approval
            # Optional personal info
            cpf=request.cpf,
            rg=request.rg,
            birth_date=request.birth_date,
            gender=request.gender,
            marital_status=request.marital_status,
            phone=request.phone,
            mobile_phone=request.mobile_phone,
            # Address
            address=request.address,
            address_number=request.address_number,
            address_complement=request.address_complement,
            neighborhood=request.neighborhood,
            city=request.city,
            state=request.state,
            zip_code=request.zip_code,
            country=request.country,
            # Banking
            bank_name=request.bank_name,
            bank_account=request.bank_account,
            bank_agency=request.bank_agency,
            bank_account_type=request.bank_account_type,
            pix=request.pix,
            # Emergency contact
            emergency_contact_name=request.emergency_contact_name,
            emergency_contact_phone=request.emergency_contact_phone,
            emergency_contact_relationship=request.emergency_contact_relationship,
            # Additional
            education=request.education,
            notes=request.notes,
        )
        db.add(new_employee)
        await db.flush()  # Get employee ID

        # Mark invitation as used
        invitation.is_used = True
        invitation.used_at = datetime.utcnow()
        invitation.used_by_id = new_employee.id

        # Commit transaction
        await db.commit()
        await db.refresh(new_employee)

        # TODO: Send registration confirmation email (Phase 2)
        # await email_service.send_registration_confirmation_email(new_employee.email, new_employee.name)

        # Return user data (no tokens - needs approval first)
        return {
            "message": "Cadastro realizado com sucesso. Aguarde aprovação do gestor.",
            "user": UserResponse.model_validate(new_employee),
            "requiresApproval": True,
        }

    except Exception as e:
        await db.rollback()
        print(f"Employee registration error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Erro interno do servidor",
        )


@router.post("/login", response_model=LoginResponse)
@limiter.limit(RATE_LIMITS["login"])
async def login(
    http_request: Request,
    credentials: LoginRequest,
    db: AsyncSession = Depends(get_db),
):
    """
    User login endpoint.

    Authenticates user with email and password, returns JWT tokens.

    Args:
        credentials: Login credentials (email and password)
        db: Database session

    Returns:
        User data with access and refresh tokens

    Raises:
        HTTPException 401: Invalid credentials
        HTTPException 403: Account inactive or pending approval
    """
    # Find user by email
    result = await db.execute(select(User).where(User.email == credentials.email))
    user = result.scalar_one_or_none()

    # Generic error message to avoid user enumeration
    if not user:
        raise CredentialsException(detail="Credenciais inválidas")

    # Verify password
    if not verify_password(credentials.password, user.password):
        raise CredentialsException(detail="Credenciais inválidas")

    # Check if user is active
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Conta desativada",
        )

    # Check if employee is approved
    if user.role == "employee" and not user.is_approved:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Conta aguardando aprovação do gestor",
        )

    # Generate JWT tokens
    tokens = JwtService.generate_tokens(user.id, user.email)

    # Save refresh token to database for rotation
    user.refresh_token = tokens["refreshToken"]
    await db.commit()
    await db.refresh(user)

    # Return user data and tokens
    return LoginResponse(
        user=UserResponse.model_validate(user),
        accessToken=tokens["accessToken"],
        refreshToken=tokens["refreshToken"],
    )


@router.post("/refresh-token", response_model=TokenResponse)
async def refresh_token(
    request: RefreshTokenRequest,
    db: AsyncSession = Depends(get_db),
):
    """
    Refresh access token using refresh token.

    Implements token rotation for security.

    Args:
        request: Refresh token request
        db: Database session

    Returns:
        New access and refresh tokens

    Raises:
        HTTPException 400: Missing refresh token
        HTTPException 401: Invalid or expired refresh token
        HTTPException 403: Account inactive or pending approval
    """
    refresh_token = request.refresh_token

    if not refresh_token:
        raise BadRequestException(detail="Refresh token is required")

    try:
        # Verify JWT signature and expiration
        payload = JwtService.verify_refresh_token(refresh_token)
        user_id = payload.get("userId")

        if not user_id:
            raise CredentialsException(detail="Invalid refresh token")

        # Get user from database
        result = await db.execute(select(User).where(User.id == user_id))
        user = result.scalar_one_or_none()

        if not user:
            raise CredentialsException(detail="Invalid or expired refresh token")

        # Verify token matches database (prevents token reuse)
        if user.refresh_token != refresh_token:
            # Token mismatch - possible security issue
            raise CredentialsException(detail="Invalid or expired refresh token")

        # Check if user is active
        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Conta desativada",
            )

        # Check if employee is approved
        if user.role == "employee" and not user.is_approved:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Conta aguardando aprovação do gestor",
            )

        # Generate new tokens (token rotation)
        new_tokens = JwtService.generate_tokens(user.id, user.email)

        # Update refresh token in database
        user.refresh_token = new_tokens["refreshToken"]
        await db.commit()

        # Return new tokens
        return TokenResponse(
            accessToken=new_tokens["accessToken"],
            refreshToken=new_tokens["refreshToken"],
        )

    except ValueError as e:
        raise CredentialsException(detail=str(e))
    except Exception as e:
        # Log error for debugging
        print(f"Refresh token error: {e}")
        raise CredentialsException(detail="Invalid or expired refresh token")


@router.post("/logout")
async def logout(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Logout user by invalidating refresh token.

    Args:
        current_user: Current authenticated user
        db: Database session

    Returns:
        Success message
    """
    # Clear refresh token from database
    current_user.refresh_token = None
    await db.commit()

    return {"message": "Logged out successfully"}


@router.get("/profile", response_model=UserResponse)
async def get_profile(
    current_user: User = Depends(get_current_user),
):
    """
    Get current user profile.

    Args:
        current_user: Current authenticated user

    Returns:
        User profile data
    """
    return UserResponse.model_validate(current_user)


@router.put("/profile", response_model=UserResponse)
async def update_profile(
    request: UpdateProfileRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Update user profile.

    Updates allowed fields for the current user.
    Sensitive fields like role, isActive, isApproved cannot be changed here.

    Args:
        request: Profile update data
        current_user: Current authenticated user
        db: Database session

    Returns:
        Updated user profile data
    """
    # TODO: Track changes with audit service (Phase 5)

    # Update only provided fields
    update_data = request.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        setattr(current_user, field, value)

    try:
        await db.commit()
        await db.refresh(current_user)
        return UserResponse.model_validate(current_user)
    except Exception as e:
        await db.rollback()
        print(f"Profile update error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Erro ao atualizar perfil",
        )


@router.get("/profile-photo")
async def get_profile_photo(
    current_user: User = Depends(get_current_user),
):
    """
    Get user's profile photo URL.

    Args:
        current_user: Current authenticated user

    Returns:
        Profile photo URL or null
    """
    return {
        "profilePhoto": current_user.profile_photo,
    }


@router.post("/upload-photo")
async def upload_photo(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Upload user profile photo to Cloudinary.

    Args:
        file: Image file (JPEG, PNG, GIF - max 5MB)
        current_user: Current authenticated user
        db: Database session

    Returns:
        Profile photo URL

    Raises:
        HTTPException 400: Invalid file type or size
    """
    # Validate file type
    allowed_types = ["image/jpeg", "image/jpg", "image/png", "image/gif"]
    if file.content_type not in allowed_types:
        raise BadRequestException(
            detail="Tipo de arquivo inválido. Apenas JPEG, PNG e GIF são permitidos."
        )

    # Validate file size (5MB max)
    contents = await file.read()
    await file.seek(0)  # Reset file pointer

    if len(contents) > 5 * 1024 * 1024:  # 5MB in bytes
        raise BadRequestException(detail="Arquivo muito grande. Tamanho máximo: 5MB")

    try:
        # Upload to Cloudinary
        photo_url = await CloudinaryService.upload_profile_photo(file, current_user.id)

        # Update user profile
        current_user.profile_photo = photo_url
        await db.commit()
        await db.refresh(current_user)

        return {
            "message": "Foto de perfil atualizada com sucesso",
            "profilePhoto": photo_url,
        }

    except Exception as e:
        await db.rollback()
        print(f"Photo upload error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Erro ao fazer upload da foto",
        )


@router.post("/forgot-password")
@limiter.limit(RATE_LIMITS["password_reset"])
async def forgot_password(
    http_request: Request,
    request: ForgotPasswordRequest,
    db: AsyncSession = Depends(get_db),
):
    """
    Request password reset email.

    Generates a reset token and sends email with reset link.
    Always returns success to avoid user enumeration.

    Args:
        request: Email for password reset
        db: Database session

    Returns:
        Generic success message
    """
    # Find user by email
    result = await db.execute(select(User).where(User.email == request.email))
    user = result.scalar_one_or_none()

    # Generic message to avoid user enumeration
    message = "Se o email existir, um link de recuperação será enviado"

    if user:
        # Generate reset token
        reset_token = str(uuid.uuid4())
        user.reset_password_token = reset_token
        user.reset_password_expires = datetime.utcnow() + timedelta(hours=1)

        await db.commit()

        # TODO: Send password reset email (Phase 2)
        # await email_service.send_password_reset_email(user.email, user.name, reset_token)

    return {"message": message}


@router.post("/reset-password")
async def reset_password(
    request: ResetPasswordRequest,
    db: AsyncSession = Depends(get_db),
):
    """
    Reset password with token.

    Uses the token from forgot-password to set a new password.

    Args:
        request: Reset token and new password
        db: Database session

    Returns:
        Success message

    Raises:
        HTTPException 400: Invalid or expired token
    """
    # Find user with matching token
    result = await db.execute(
        select(User).where(User.reset_password_token == request.token)
    )
    user = result.scalar_one_or_none()

    # Check if token is valid and not expired
    if (
        not user
        or not user.reset_password_expires
        or user.reset_password_expires < datetime.utcnow()
    ):
        raise BadRequestException(detail="Token inválido ou expirado")

    # Update password
    user.password = hash_password(request.new_password)
    user.reset_password_token = None
    user.reset_password_expires = None

    try:
        await db.commit()
        return {"message": "Senha redefinida com sucesso"}
    except Exception as e:
        await db.rollback()
        print(f"Reset password error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Erro ao redefinir senha",
        )


# TODO: Phase 2 remaining endpoints:
# - POST /upload-photo (upload profile photo to Cloudinary)
