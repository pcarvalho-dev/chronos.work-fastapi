"""
Audit endpoints for change tracking and audit configuration.
"""

import json
from datetime import datetime
from typing import Annotated, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import and_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.pagination import paginate_query
from app.database import get_db
from app.dependencies import get_current_active_user, require_manager
from app.models import User, UserMovementHistory
from app.schemas import (
    AuditConfigurationResponse,
    AvailableFieldResponse,
    AvailableFieldsListResponse,
    MovementHistoryListResponse,
    MovementHistoryResponse,
    UpdateAuditConfigurationRequest,
    UpdateAuditConfigurationResponse,
    UserSummaryResponse,
)
from app.services.audit_service import AuditService

router = APIRouter(prefix="/audit", tags=["Audit"])


# ============================================================================
# Movement History Endpoints
# ============================================================================


@router.get("/history", response_model=MovementHistoryListResponse)
async def get_history(
    user_id: Annotated[Optional[int], Query()] = None,
    field_name: Annotated[Optional[str], Query()] = None,
    changed_by_id: Annotated[Optional[int], Query()] = None,
    date_from: Annotated[Optional[str], Query()] = None,
    date_to: Annotated[Optional[str], Query()] = None,
    page: Annotated[int, Query(ge=1)] = 1,
    limit: Annotated[int, Query(ge=1, le=100)] = 10,
    current_user: Annotated[User, Depends(get_current_active_user)] = None,
    db: Annotated[AsyncSession, Depends(get_db)] = None,
) -> MovementHistoryListResponse:
    """
    Get user movement history (change log).

    Returns audit trail of field-level changes to users in the company.
    Manager-only access.

    Query parameters:
    - **user_id**: Filter by user ID
    - **field_name**: Filter by field name (e.g., "salary", "position")
    - **changed_by_id**: Filter by who made the change
    - **date_from**: Filter from date (YYYY-MM-DD)
    - **date_to**: Filter to date (YYYY-MM-DD)
    - **page**: Page number (default: 1)
    - **limit**: Items per page (default: 10, max: 100)
    """
    # Only managers can view audit history
    if current_user.role != "manager":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Apenas gestores podem visualizar o histórico de auditoria"
        )

    # Build base query (filter by company)
    query = select(UserMovementHistory).where(
        UserMovementHistory.company_id == current_user.company_id
    )

    # Apply filters
    if user_id:
        query = query.where(UserMovementHistory.user_id == user_id)

    if field_name:
        query = query.where(UserMovementHistory.field_name == field_name)

    if changed_by_id:
        query = query.where(UserMovementHistory.changed_by_id == changed_by_id)

    if date_from:
        try:
            date_from_dt = datetime.fromisoformat(date_from)
            query = query.where(UserMovementHistory.created_at >= date_from_dt)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid date_from format. Use YYYY-MM-DD"
            )

    if date_to:
        try:
            date_to_dt = datetime.fromisoformat(date_to)
            # End of day
            date_to_dt = date_to_dt.replace(hour=23, minute=59, second=59)
            query = query.where(UserMovementHistory.created_at <= date_to_dt)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid date_to format. Use YYYY-MM-DD"
            )

    # Order by creation date (newest first)
    query = query.order_by(UserMovementHistory.created_at.desc())

    # Paginate
    history_items, pagination = await paginate_query(
        db, query, page=page, limit=limit
    )

    # Format results
    formatted_results = []
    for history in history_items:
        # Load relationships
        await db.refresh(history, ["user", "changed_by"])

        formatted_results.append(
            MovementHistoryResponse(
                id=history.id,
                user=UserSummaryResponse(
                    id=history.user.id,
                    name=history.user.name,
                    email=history.user.email,
                ),
                field_name=history.field_name,
                field_display_name=AuditService.get_field_display_name(
                    history.field_name
                ),
                old_value=json.loads(history.old_value) if history.old_value else None,
                new_value=json.loads(history.new_value) if history.new_value else None,
                diff=history.diff,
                changed_by=UserSummaryResponse(
                    id=history.changed_by.id,
                    name=history.changed_by.name,
                    email=history.changed_by.email,
                ),
                justification=history.justification,
                ip_address=history.ip_address,
                created_at=history.created_at,
            )
        )

    return MovementHistoryListResponse(
        data=formatted_results,
        pagination=pagination.model_dump()
    )


# ============================================================================
# Audit Configuration Endpoints
# ============================================================================


@router.get("/configuration", response_model=AuditConfigurationResponse, dependencies=[Depends(require_manager)])
async def get_configuration(
    current_user: Annotated[User, Depends(get_current_active_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> AuditConfigurationResponse:
    """
    Get audit configuration for manager's company (manager only).

    Returns the current audit settings including:
    - Tracked fields list
    - Whether justification is required
    - Whether audit is enabled
    """
    if not current_user.company_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Usuário não possui empresa associada"
        )

    # Get or create configuration
    config = await AuditService.get_or_create_audit_configuration(
        db, current_user.company_id
    )

    return AuditConfigurationResponse(
        tracked_fields=config.tracked_fields_list,
        require_justification=config.require_justification,
        is_enabled=config.is_enabled,
        updated_at=config.updated_at,
    )


@router.put("/configuration", response_model=UpdateAuditConfigurationResponse, dependencies=[Depends(require_manager)])
async def update_configuration(
    request: UpdateAuditConfigurationRequest,
    current_user: Annotated[User, Depends(get_current_active_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> UpdateAuditConfigurationResponse:
    """
    Update audit configuration (manager only).

    - **tracked_fields**: List of field names to track (e.g., ["salary", "position"])
    - **require_justification**: Whether to require justification for changes
    - **is_enabled**: Enable or disable audit tracking

    Example tracked fields:
    - salary, position, department
    - is_active, is_approved, role
    - hire_date, employment_type, work_schedule
    """
    if not current_user.company_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Usuário não possui empresa associada"
        )

    # Get or create configuration
    config = await AuditService.get_or_create_audit_configuration(
        db, current_user.company_id
    )

    # Update configuration
    config.set_tracked_fields_list(request.tracked_fields)
    config.require_justification = request.require_justification
    config.is_enabled = request.is_enabled
    config.updated_at = datetime.utcnow()

    await db.commit()
    await db.refresh(config)

    return UpdateAuditConfigurationResponse(
        message="Configuração de auditoria atualizada com sucesso",
        data=AuditConfigurationResponse(
            tracked_fields=config.tracked_fields_list,
            require_justification=config.require_justification,
            is_enabled=config.is_enabled,
            updated_at=config.updated_at,
        ),
    )


# ============================================================================
# Available Fields Endpoint
# ============================================================================


@router.get("/available-fields", response_model=AvailableFieldsListResponse, dependencies=[Depends(require_manager)])
async def get_available_fields() -> AvailableFieldsListResponse:
    """
    Get all available fields for tracking (manager only).

    Returns a list of all user fields that can be tracked in the audit system,
    with their display names in Portuguese.

    Useful for building UI configuration interfaces.
    """
    fields = AuditService.get_all_trackable_fields()

    return AvailableFieldsListResponse(
        data=[AvailableFieldResponse(**field) for field in fields]
    )
