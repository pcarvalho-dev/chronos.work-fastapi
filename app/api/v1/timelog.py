"""
Time tracking endpoints for check-in/checkout with GPS and photos.
"""

from datetime import datetime
from decimal import Decimal
from typing import Annotated, Optional

from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, UploadFile, status
from sqlalchemy import and_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_active_user, require_manager
from app.models import User, UserCheckIn
from app.schemas import (
    ApproveSuccessResponse,
    ApproveTimeLogRequest,
    CheckInSuccessResponse,
    CheckOutSuccessResponse,
    ManualCheckInRequest,
    ManualCheckInSuccessResponse,
    ManualCheckOutRequest,
    ManualCheckOutSuccessResponse,
    MessageResponse,
    RejectSuccessResponse,
    RejectTimeLogRequest,
    UserCheckInResponse,
    UserCheckInWithUserResponse,
)
from app.services.cloudinary_service import CloudinaryService
from app.services.location_service import LocationService

router = APIRouter(prefix="/timelog", tags=["Time Tracking"])


# ============================================================================
# Check-in/Check-out Endpoints
# ============================================================================


@router.post("/checkin", response_model=CheckInSuccessResponse, status_code=status.HTTP_201_CREATED)
async def check_in(
    latitude: Annotated[Decimal, Form(...)],
    longitude: Annotated[Decimal, Form(...)],
    photo: Annotated[UploadFile, File(...)],
    current_user: Annotated[User, Depends(get_current_active_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> CheckInSuccessResponse:
    """
    Check in with photo and GPS coordinates.

    - **photo**: Photo file (required, max 5MB, jpg/png/webp)
    - **latitude**: GPS latitude (-90 to 90)
    - **longitude**: GPS longitude (-180 to 180)

    Returns the created check-in record with location address.
    """
    # Validate photo
    if not photo:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Photo is required for check-in"
        )

    # Validate coordinates
    if not LocationService.is_valid_coordinates(latitude, longitude):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid coordinates"
        )

    # Check if user already has an active check-in
    result = await db.execute(
        select(UserCheckIn).where(
            and_(
                UserCheckIn.user_id == current_user.id,
                UserCheckIn.check_out.is_(None)
            )
        )
    )
    active_check_in = result.scalar_one_or_none()

    if active_check_in:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User already checked in"
        )

    # Upload photo to Cloudinary
    photo_url = await CloudinaryService.upload_checkin_photo(photo)

    # Get address from coordinates
    location = await LocationService.get_address_from_coordinates(latitude, longitude)

    # Create check-in record
    check_in_record = UserCheckIn(
        user_id=current_user.id,
        check_in=datetime.utcnow(),
        check_in_photo=photo_url,
        latitude=latitude,
        longitude=longitude,
        check_in_location=location,
    )

    db.add(check_in_record)
    await db.commit()
    await db.refresh(check_in_record)

    return CheckInSuccessResponse(
        message="Checked in successfully",
        checkIn=UserCheckInResponse.model_validate(check_in_record)
    )


@router.post("/checkout", response_model=CheckOutSuccessResponse)
async def check_out(
    latitude: Annotated[Decimal, Form(...)],
    longitude: Annotated[Decimal, Form(...)],
    photo: Annotated[UploadFile, File(...)],
    current_user: Annotated[User, Depends(get_current_active_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> CheckOutSuccessResponse:
    """
    Check out with photo and GPS coordinates.

    - **photo**: Photo file (required, max 5MB, jpg/png/webp)
    - **latitude**: GPS latitude (-90 to 90)
    - **longitude**: GPS longitude (-180 to 180)

    Returns the updated time log record with checkout information.
    """
    # Validate photo
    if not photo:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Photo is required for check-out"
        )

    # Validate coordinates
    if not LocationService.is_valid_coordinates(latitude, longitude):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid coordinates"
        )

    # Find active check-in
    result = await db.execute(
        select(UserCheckIn).where(
            and_(
                UserCheckIn.user_id == current_user.id,
                UserCheckIn.check_out.is_(None)
            )
        )
    )
    time_log = result.scalar_one_or_none()

    if not time_log:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User not checked in"
        )

    # Upload photo to Cloudinary
    photo_url = await CloudinaryService.upload_checkin_photo(photo)

    # Get address from coordinates
    location = await LocationService.get_address_from_coordinates(latitude, longitude)

    # Update check-out information
    time_log.check_out = datetime.utcnow()
    time_log.check_out_photo = photo_url
    time_log.out_latitude = latitude
    time_log.out_longitude = longitude
    time_log.check_out_location = location

    await db.commit()
    await db.refresh(time_log)

    return CheckOutSuccessResponse(
        message="Checked out successfully",
        timeLog=UserCheckInResponse.model_validate(time_log)
    )


# ============================================================================
# Manual Check-in/Check-out Endpoints (Retroactive)
# ============================================================================


@router.post("/manual-checkin", response_model=ManualCheckInSuccessResponse, status_code=status.HTTP_201_CREATED)
async def manual_check_in(
    request: ManualCheckInRequest,
    current_user: Annotated[User, Depends(get_current_active_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ManualCheckInSuccessResponse:
    """
    Create a manual (retroactive) check-in entry.

    Requires manager approval. Use this when an employee forgot to check in.

    - **check_in**: Check-in timestamp (ISO 8601)
    - **reason**: Reason for manual entry (5-500 chars)
    - **check_in_location**: Location description (required)
    - **latitude**: Optional GPS latitude
    - **longitude**: Optional GPS longitude
    """
    # Check if user has an active check-in
    result = await db.execute(
        select(UserCheckIn).where(
            and_(
                UserCheckIn.user_id == current_user.id,
                UserCheckIn.check_out.is_(None)
            )
        )
    )
    active_check_in = result.scalar_one_or_none()

    if active_check_in:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Você já possui um check-in ativo. Faça o check-out primeiro."
        )

    # Create manual check-in entry
    manual_check_in_record = UserCheckIn(
        user_id=current_user.id,
        check_in=request.check_in,
        check_in_location=request.check_in_location,
        latitude=request.latitude,
        longitude=request.longitude,
        is_manual=True,
        reason=request.reason,
        status="pending_approval",
    )

    db.add(manual_check_in_record)
    await db.commit()
    await db.refresh(manual_check_in_record)

    return ManualCheckInSuccessResponse(
        message="Lançamento manual de check-in criado. Aguardando aprovação.",
        checkIn=UserCheckInResponse.model_validate(manual_check_in_record)
    )


@router.post("/manual-checkout", response_model=ManualCheckOutSuccessResponse)
async def manual_check_out(
    request: ManualCheckOutRequest,
    current_user: Annotated[User, Depends(get_current_active_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ManualCheckOutSuccessResponse:
    """
    Create a manual (retroactive) check-out entry.

    Requires manager approval. Use this when an employee forgot to check out.

    - **time_log_id**: ID of the time log entry to update
    - **check_out**: Check-out timestamp (ISO 8601)
    - **reason**: Reason for manual entry (5-500 chars)
    - **check_out_location**: Location description (required)
    - **out_latitude**: Optional GPS latitude
    - **out_longitude**: Optional GPS longitude
    """
    # Find the time log entry
    result = await db.execute(
        select(UserCheckIn).where(
            and_(
                UserCheckIn.id == request.time_log_id,
                UserCheckIn.user_id == current_user.id
            )
        )
    )
    time_log = result.scalar_one_or_none()

    if not time_log:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Registro de ponto não encontrado"
        )

    if time_log.check_out:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Este registro já possui check-out"
        )

    # Update with manual check-out
    time_log.check_out = request.check_out
    time_log.check_out_location = request.check_out_location
    time_log.out_latitude = request.out_latitude
    time_log.out_longitude = request.out_longitude
    time_log.is_manual = True
    time_log.reason = request.reason
    time_log.status = "pending_approval"

    await db.commit()
    await db.refresh(time_log)

    return ManualCheckOutSuccessResponse(
        message="Lançamento manual de check-out criado. Aguardando aprovação.",
        timeLog=UserCheckInResponse.model_validate(time_log)
    )


# ============================================================================
# Manager Approval Endpoints
# ============================================================================


@router.post("/approve", response_model=ApproveSuccessResponse, dependencies=[Depends(require_manager)])
async def approve_time_log(
    request: ApproveTimeLogRequest,
    current_user: Annotated[User, Depends(get_current_active_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ApproveSuccessResponse:
    """
    Approve a manual time log entry (manager only).

    - **time_log_id**: ID of the time log entry to approve

    Only managers can approve manual time entries from their company employees.
    """
    # Find the time log entry with user relationship
    result = await db.execute(
        select(UserCheckIn).where(UserCheckIn.id == request.time_log_id)
    )
    time_log = result.scalar_one_or_none()

    if not time_log:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Registro de ponto não encontrado"
        )

    # Load user relationship
    await db.refresh(time_log, ["user"])

    # Verify the time log belongs to an employee from the same company
    if time_log.user.company_id != current_user.company_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Você só pode aprovar registros de funcionários da sua empresa"
        )

    if not time_log.is_manual:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Este registro não é um lançamento manual"
        )

    if time_log.status != "pending_approval":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Este registro já foi processado"
        )

    # Approve the time log
    time_log.status = "approved"
    time_log.approved_by = current_user.id
    time_log.approval_date = datetime.utcnow()

    await db.commit()
    await db.refresh(time_log)

    return ApproveSuccessResponse(
        message="Lançamento manual aprovado com sucesso",
        timeLog=UserCheckInResponse.model_validate(time_log)
    )


@router.post("/reject", response_model=RejectSuccessResponse, dependencies=[Depends(require_manager)])
async def reject_time_log(
    request: RejectTimeLogRequest,
    current_user: Annotated[User, Depends(get_current_active_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> RejectSuccessResponse:
    """
    Reject a manual time log entry (manager only).

    - **time_log_id**: ID of the time log entry to reject
    - **rejection_reason**: Reason for rejection (5-500 chars)

    Only managers can reject manual time entries from their company employees.
    """
    # Find the time log entry with user relationship
    result = await db.execute(
        select(UserCheckIn).where(UserCheckIn.id == request.time_log_id)
    )
    time_log = result.scalar_one_or_none()

    if not time_log:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Registro de ponto não encontrado"
        )

    # Load user relationship
    await db.refresh(time_log, ["user"])

    # Verify the time log belongs to an employee from the same company
    if time_log.user.company_id != current_user.company_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Você só pode rejeitar registros de funcionários da sua empresa"
        )

    if not time_log.is_manual:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Este registro não é um lançamento manual"
        )

    if time_log.status != "pending_approval":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Este registro já foi processado"
        )

    # Reject the time log
    time_log.status = "rejected"
    time_log.approved_by = current_user.id
    time_log.approval_date = datetime.utcnow()
    time_log.rejection_reason = request.rejection_reason

    await db.commit()
    await db.refresh(time_log)

    return RejectSuccessResponse(
        message="Lançamento manual rejeitado",
        timeLog=UserCheckInResponse.model_validate(time_log)
    )


# ============================================================================
# Query Endpoints
# ============================================================================


@router.get("/pending", response_model=list[UserCheckInWithUserResponse], dependencies=[Depends(require_manager)])
async def get_pending_time_logs(
    current_user: Annotated[User, Depends(get_current_active_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> list[UserCheckInWithUserResponse]:
    """
    Get all pending manual time log entries for approval (manager only).

    Returns all manual time entries with status 'pending_approval' from company employees.
    """
    # Get all pending time logs from employees of the same company
    result = await db.execute(
        select(UserCheckIn)
        .join(User, UserCheckIn.user_id == User.id)
        .where(
            and_(
                UserCheckIn.status == "pending_approval",
                UserCheckIn.is_manual == True,
                User.company_id == current_user.company_id
            )
        )
        .order_by(UserCheckIn.check_in.desc())
    )
    pending_time_logs = result.scalars().all()

    # Build response with user details
    response = []
    for time_log in pending_time_logs:
        await db.refresh(time_log, ["user"])

        time_log_dict = UserCheckInWithUserResponse.model_validate(time_log).model_dump()
        time_log_dict["user_name"] = time_log.user.name
        time_log_dict["user_email"] = time_log.user.email

        response.append(UserCheckInWithUserResponse(**time_log_dict))

    return response


@router.get("", response_model=list[UserCheckInResponse])
async def get_time_logs(
    start_date: Annotated[Optional[str], Query(description="Filter from date (YYYY-MM-DD)")] = None,
    end_date: Annotated[Optional[str], Query(description="Filter to date (YYYY-MM-DD)")] = None,
    current_user: Annotated[User, Depends(get_current_active_user)] = None,
    db: Annotated[AsyncSession, Depends(get_db)] = None,
) -> list[UserCheckInResponse]:
    """
    Get all time logs for the authenticated user.

    Returns all check-in/out records including photos, coordinates, and location addresses.

    Query parameters:
    - **start_date**: Filter logs from this date (inclusive, format: YYYY-MM-DD)
    - **end_date**: Filter logs until this date (inclusive, format: YYYY-MM-DD)
    """
    # Build query
    query = select(UserCheckIn).where(UserCheckIn.user_id == current_user.id)

    # Add date filters if provided
    if start_date:
        try:
            start = datetime.fromisoformat(start_date)
            start = start.replace(hour=0, minute=0, second=0, microsecond=0)
            query = query.where(UserCheckIn.check_in >= start)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid start_date format. Use YYYY-MM-DD"
            )

    if end_date:
        try:
            end = datetime.fromisoformat(end_date)
            end = end.replace(hour=23, minute=59, second=59, microsecond=999999)
            query = query.where(UserCheckIn.check_in <= end)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid end_date format. Use YYYY-MM-DD"
            )

    # Execute query
    query = query.order_by(UserCheckIn.check_in.desc())
    result = await db.execute(query)
    time_logs = result.scalars().all()

    return [UserCheckInResponse.model_validate(log) for log in time_logs]
