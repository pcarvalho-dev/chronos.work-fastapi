"""
Shared dependencies for FastAPI routes.
Includes authentication, authorization, and database session management.
"""

from typing import Annotated

from fastapi import Depends, Header, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import ForbiddenException, UnauthorizedException
from app.database import get_db
from app.models.user import User
from app.services.jwt_service import JwtService


async def get_current_user(
    authorization: Annotated[str | None, Header()] = None,
    db: AsyncSession = Depends(get_db),
) -> User:
    """
    Dependency to get the current authenticated user from JWT token.

    Args:
        authorization: Authorization header with Bearer token
        db: Database session

    Returns:
        Current authenticated user

    Raises:
        UnauthorizedException: If token is missing, invalid, or user not found

    Example:
        @app.get("/profile")
        async def get_profile(current_user: User = Depends(get_current_user)):
            return current_user
    """
    if not authorization or not authorization.startswith("Bearer "):
        raise UnauthorizedException(detail="Token de autenticação não fornecido")

    token = authorization.replace("Bearer ", "")

    try:
        # Verify and decode token
        payload = JwtService.verify_access_token(token)
        user_id = payload.get("userId")

        if not user_id:
            raise UnauthorizedException(detail="Token inválido")

        # Fetch user from database
        result = await db.execute(select(User).where(User.id == user_id))
        user = result.scalar_one_or_none()

        if not user:
            raise UnauthorizedException(detail="Usuário não encontrado")

        # Check if user is active
        if not user.is_active:
            raise UnauthorizedException(detail="Usuário inativo")

        # Check if user is approved (for employees)
        if user.role == "employee" and not user.is_approved:
            raise UnauthorizedException(
                detail="Usuário aguardando aprovação do gestor"
            )

        return user

    except ValueError as e:
        raise UnauthorizedException(detail=str(e))
    except Exception:
        raise UnauthorizedException(detail="Token inválido ou expirado")


async def get_current_active_user(
    current_user: User = Depends(get_current_user),
) -> User:
    """
    Dependency to ensure user is active and approved.

    Args:
        current_user: Current user from get_current_user

    Returns:
        Active and approved user

    Raises:
        ForbiddenException: If user is not active or approved
    """
    if not current_user.is_active:
        raise ForbiddenException(detail="Usuário inativo")

    if current_user.role == "employee" and not current_user.is_approved:
        raise ForbiddenException(detail="Usuário aguardando aprovação")

    return current_user


async def require_manager(
    current_user: User = Depends(get_current_active_user),
) -> User:
    """
    Dependency to require manager role.

    Args:
        current_user: Current active user

    Returns:
        User with manager role

    Raises:
        ForbiddenException: If user is not a manager

    Example:
        @app.get("/manager/company")
        async def get_company(user: User = Depends(require_manager)):
            return user.company
    """
    if current_user.role != "manager":
        raise ForbiddenException(
            detail="Acesso negado. Apenas gestores podem acessar este recurso."
        )

    return current_user


async def require_hr(
    current_user: User = Depends(get_current_active_user),
) -> User:
    """
    Dependency to require HR role.

    Args:
        current_user: Current active user

    Returns:
        User with HR or manager role

    Raises:
        ForbiddenException: If user is not HR or manager
    """
    if current_user.role not in ["hr", "manager", "admin"]:
        raise ForbiddenException(
            detail="Acesso negado. Apenas RH ou gestores podem acessar este recurso."
        )

    return current_user


async def require_admin(
    current_user: User = Depends(get_current_active_user),
) -> User:
    """
    Dependency to require admin role.

    Args:
        current_user: Current active user

    Returns:
        User with admin role

    Raises:
        ForbiddenException: If user is not an admin
    """
    if current_user.role != "admin":
        raise ForbiddenException(
            detail="Acesso negado. Apenas administradores podem acessar este recurso."
        )

    return current_user


async def can_view_audit(
    current_user: User = Depends(get_current_active_user),
) -> User:
    """
    Dependency to check if user can view audit logs.

    Args:
        current_user: Current active user

    Returns:
        User with permission to view audit logs

    Raises:
        ForbiddenException: If user cannot view audit logs
    """
    if current_user.role not in ["manager", "hr", "admin"]:
        raise ForbiddenException(
            detail="Acesso negado. Apenas gestores, RH ou admins podem visualizar logs de auditoria."
        )

    return current_user


async def can_manage_audit_config(
    current_user: User = Depends(get_current_active_user),
) -> User:
    """
    Dependency to check if user can manage audit configuration.

    Args:
        current_user: Current active user

    Returns:
        User with permission to manage audit config

    Raises:
        ForbiddenException: If user cannot manage audit config
    """
    if current_user.role not in ["manager", "admin"]:
        raise ForbiddenException(
            detail="Acesso negado. Apenas gestores ou admins podem gerenciar configurações de auditoria."
        )

    return current_user
