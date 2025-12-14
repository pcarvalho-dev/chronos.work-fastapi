"""
Manager endpoints for company and employee management.
"""

from datetime import datetime, timedelta
from typing import Annotated, Optional
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import and_, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.pagination import paginate_query
from app.database import get_db
from app.dependencies import get_current_active_user, require_manager
from app.models import Company, Invitation, User
from app.schemas import (
    ApproveEmployeeRequest,
    ApproveEmployeeSuccessResponse,
    CompanyResponse,
    CompanySuccessResponse,
    CreateInvitationRequest,
    CreateInvitationSuccessResponse,
    EmployeeResponse,
    EmployeesListResponse,
    InvitationResponse,
    InvitationsListResponse,
    MessageResponse,
    UpdateCompanyRequest,
)
from app.services.email_service import EmailService

router = APIRouter(prefix="/manager", tags=["Manager"], dependencies=[Depends(require_manager)])


# ============================================================================
# Company Management Endpoints
# ============================================================================


@router.get("/company", response_model=CompanyResponse)
async def get_company(
    current_user: Annotated[User, Depends(get_current_active_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> CompanyResponse:
    """
    Get company information (manager only).

    Returns complete company details for the manager's company.
    """
    # Get company
    result = await db.execute(
        select(Company).where(Company.id == current_user.company_id)
    )
    company = result.scalar_one_or_none()

    if not company:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Empresa não encontrada"
        )

    return CompanyResponse.model_validate(company)


@router.put("/company", response_model=CompanySuccessResponse)
async def update_company(
    request: UpdateCompanyRequest,
    current_user: Annotated[User, Depends(get_current_active_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> CompanySuccessResponse:
    """
    Update company information (manager only).

    - **name**: Company name (optional)
    - **cnpj**: CNPJ (optional, must be unique)
    - **address**, **city**, **state**, **zip_code**: Location info
    - **phone**, **email**, **website**: Contact info
    - **industry**, **size**, **description**: Company details
    - **logo_url**: Logo URL (optional)

    Only provided fields will be updated.
    """
    # Get company
    result = await db.execute(
        select(Company).where(Company.id == current_user.company_id)
    )
    company = result.scalar_one_or_none()

    if not company:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Empresa não encontrada"
        )

    # Check if CNPJ is being updated and if it's already in use
    if request.cnpj and request.cnpj != company.cnpj:
        result = await db.execute(
            select(Company).where(Company.cnpj == request.cnpj)
        )
        existing_company = result.scalar_one_or_none()

        if existing_company:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="CNPJ já está em uso"
            )

    # Update company with provided fields
    update_data = request.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(company, field, value)

    company.updated_at = datetime.utcnow()

    await db.commit()
    await db.refresh(company)

    return CompanySuccessResponse(
        message="Empresa atualizada com sucesso",
        company=CompanyResponse.model_validate(company)
    )


# ============================================================================
# Invitation Management Endpoints
# ============================================================================


@router.post("/invitations", response_model=CreateInvitationSuccessResponse, status_code=status.HTTP_201_CREATED)
async def create_invitation(
    request: CreateInvitationRequest,
    current_user: Annotated[User, Depends(get_current_active_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> CreateInvitationSuccessResponse:
    """
    Create employee invitation (manager only).

    - **email**: Employee email (required, must be unique)
    - **name**: Employee name (optional)
    - **position**: Job position (optional)
    - **department**: Department (optional)
    - **expires_at**: Expiration date (optional, defaults to 7 days)

    Sends invitation email with unique code.
    """
    # Check if user already exists
    result = await db.execute(
        select(User).where(User.email == request.email)
    )
    existing_user = result.scalar_one_or_none()

    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Usuário com este email já existe"
        )

    # Check if active invitation already exists
    result = await db.execute(
        select(Invitation).where(
            and_(
                Invitation.email == request.email,
                Invitation.is_active == True,
                Invitation.is_used == False
            )
        )
    )
    existing_invitation = result.scalar_one_or_none()

    if existing_invitation:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Convite já existe para este email"
        )

    # Generate unique 8-character code
    code = str(uuid4()).replace("-", "")[:8].upper()

    # Set expiration date (default 7 days)
    expires_at = request.expires_at or datetime.utcnow() + timedelta(days=7)

    # Create invitation
    invitation = Invitation(
        code=code,
        email=request.email,
        name=request.name,
        position=request.position,
        department=request.department,
        company_id=current_user.company_id,
        created_by_id=current_user.id,
        expires_at=expires_at,
    )

    db.add(invitation)
    await db.commit()
    await db.refresh(invitation)

    # Send invitation email (async, don't wait)
    try:
        await EmailService.send_invitation_email(
            request.email,
            request.name or "Funcionário",
            code,
            current_user.name
        )
    except Exception as e:
        print(f"Error sending invitation email: {e}")

    return CreateInvitationSuccessResponse(
        message="Convite criado com sucesso",
        invitation=InvitationResponse.model_validate(invitation)
    )


@router.get("/invitations", response_model=InvitationsListResponse)
async def get_invitations(
    page: Annotated[int, Query(ge=1)] = 1,
    limit: Annotated[int, Query(ge=1, le=100)] = 10,
    status_filter: Annotated[Optional[str], Query(alias="status")] = None,
    current_user: Annotated[User, Depends(get_current_active_user)] = None,
    db: Annotated[AsyncSession, Depends(get_db)] = None,
) -> InvitationsListResponse:
    """
    Get all invitations for manager's company (manager only).

    Query parameters:
    - **page**: Page number (default: 1)
    - **limit**: Items per page (default: 10, max: 100)
    - **status**: Filter by status (used, active, expired)

    Status filters:
    - **used**: Invitations that have been used
    - **active**: Active invitations (not used, not expired)
    - **expired**: Expired invitations (not used, past expiration date)
    """
    # Build base query
    query = select(Invitation).where(
        Invitation.company_id == current_user.company_id
    )

    # Apply status filter
    if status_filter == "used":
        query = query.where(Invitation.is_used == True)
    elif status_filter == "active":
        query = query.where(
            and_(
                Invitation.is_used == False,
                Invitation.is_active == True
            )
        )
    elif status_filter == "expired":
        query = query.where(
            and_(
                Invitation.is_used == False,
                Invitation.expires_at < datetime.utcnow()
            )
        )

    # Order by creation date (newest first)
    query = query.order_by(Invitation.created_at.desc())

    # Paginate query
    invitations, pagination = await paginate_query(
        db, query, page=page, limit=limit
    )

    return InvitationsListResponse(
        invitations=[InvitationResponse.model_validate(inv) for inv in invitations],
        pagination=pagination
    )


@router.delete("/invitations/{invitation_id}", response_model=MessageResponse)
async def cancel_invitation(
    invitation_id: int,
    current_user: Annotated[User, Depends(get_current_active_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> MessageResponse:
    """
    Cancel an invitation (manager only).

    - **invitation_id**: ID of the invitation to cancel

    Only the manager from the same company can cancel invitations.
    Cannot cancel invitations that have already been used.
    """
    # Find invitation
    result = await db.execute(
        select(Invitation).where(
            and_(
                Invitation.id == invitation_id,
                Invitation.company_id == current_user.company_id
            )
        )
    )
    invitation = result.scalar_one_or_none()

    if not invitation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Convite não encontrado"
        )

    if invitation.is_used:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Convite já foi utilizado"
        )

    # Mark as inactive
    invitation.is_active = False
    await db.commit()

    return MessageResponse(message="Convite cancelado com sucesso")


# ============================================================================
# Employee Management Endpoints
# ============================================================================


@router.get("/employees/pending", response_model=EmployeesListResponse)
async def get_pending_approvals(
    page: Annotated[int, Query(ge=1)] = 1,
    limit: Annotated[int, Query(ge=1, le=100)] = 10,
    search: Annotated[Optional[str], Query()] = None,
    current_user: Annotated[User, Depends(get_current_active_user)] = None,
    db: Annotated[AsyncSession, Depends(get_db)] = None,
) -> EmployeesListResponse:
    """
    Get pending employee approvals (manager only).

    Returns all employees from manager's company that are pending approval.

    Query parameters:
    - **page**: Page number (default: 1)
    - **limit**: Items per page (default: 10, max: 100)
    - **search**: Search by name or email
    """
    # Build base query
    query = select(User).where(
        and_(
            User.company_id == current_user.company_id,
            User.role == "employee",
            User.is_approved == False
        )
    )

    # Apply search filter
    if search:
        search_pattern = f"%{search}%"
        query = query.where(
            or_(
                User.name.ilike(search_pattern),
                User.email.ilike(search_pattern)
            )
        )

    # Order by creation date (newest first)
    query = query.order_by(User.created_at.desc())

    # Paginate query
    employees, pagination = await paginate_query(
        db, query, page=page, limit=limit
    )

    return EmployeesListResponse(
        employees=[EmployeeResponse.model_validate(emp) for emp in employees],
        pagination=pagination
    )


@router.get("/employees", response_model=EmployeesListResponse)
async def get_employees(
    page: Annotated[int, Query(ge=1)] = 1,
    limit: Annotated[int, Query(ge=1, le=100)] = 10,
    status_filter: Annotated[Optional[str], Query(alias="status")] = None,
    search: Annotated[Optional[str], Query()] = None,
    current_user: Annotated[User, Depends(get_current_active_user)] = None,
    db: Annotated[AsyncSession, Depends(get_db)] = None,
) -> EmployeesListResponse:
    """
    Get all employees from manager's company (manager only).

    Query parameters:
    - **page**: Page number (default: 1)
    - **limit**: Items per page (default: 10, max: 100)
    - **status**: Filter by status (approved, pending, active, inactive)
    - **search**: Search by name or email

    Status filters:
    - **approved**: Approved employees
    - **pending**: Pending approval
    - **active**: Active employees (is_active=true)
    - **inactive**: Inactive employees (is_active=false)
    """
    # Build base query
    query = select(User).where(
        and_(
            User.company_id == current_user.company_id,
            User.role == "employee"
        )
    )

    # Apply status filter
    if status_filter == "approved":
        query = query.where(User.is_approved == True)
    elif status_filter == "pending":
        query = query.where(User.is_approved == False)
    elif status_filter == "active":
        query = query.where(User.is_active == True)
    elif status_filter == "inactive":
        query = query.where(User.is_active == False)

    # Apply search filter
    if search:
        search_pattern = f"%{search}%"
        query = query.where(
            or_(
                User.name.ilike(search_pattern),
                User.email.ilike(search_pattern)
            )
        )

    # Order by creation date (newest first)
    query = query.order_by(User.created_at.desc())

    # Paginate query
    employees, pagination = await paginate_query(
        db, query, page=page, limit=limit
    )

    return EmployeesListResponse(
        employees=[EmployeeResponse.model_validate(emp) for emp in employees],
        pagination=pagination
    )


@router.post("/employees/approve", response_model=ApproveEmployeeSuccessResponse)
async def approve_employee(
    request: ApproveEmployeeRequest,
    current_user: Annotated[User, Depends(get_current_active_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ApproveEmployeeSuccessResponse:
    """
    Approve or reject an employee (manager only).

    - **user_id**: Employee user ID
    - **approved**: True to approve, False to reject
    - **notes**: Optional notes about the decision

    Sends approval or rejection email to the employee.
    When approved, the employee is automatically activated.
    """
    # Find employee
    result = await db.execute(
        select(User).where(
            and_(
                User.id == request.user_id,
                User.company_id == current_user.company_id,
                User.role == "employee"
            )
        )
    )
    employee = result.scalar_one_or_none()

    if not employee:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Funcionário não encontrado"
        )

    # Update approval status
    employee.is_approved = request.approved
    employee.is_active = request.approved  # Auto-activate if approved

    if request.notes:
        employee.notes = request.notes

    employee.updated_at = datetime.utcnow()

    await db.commit()
    await db.refresh(employee)

    # Send approval/rejection email (async, don't wait)
    try:
        if request.approved:
            await EmailService.send_approval_email(employee.email, employee.name)
        else:
            await EmailService.send_rejection_email(employee.email, employee.name, request.notes)
    except Exception as e:
        print(f"Error sending approval/rejection email: {e}")

    return ApproveEmployeeSuccessResponse(
        message="Funcionário aprovado com sucesso" if request.approved else "Funcionário rejeitado",
        employee={
            "id": employee.id,
            "name": employee.name,
            "email": employee.email,
            "isApproved": employee.is_approved,
            "isActive": employee.is_active,
        }
    )
