"""
Authentication logging service for security monitoring.
"""

from typing import Optional

from fastapi import Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import AuthLog, User


class AuthLogger:
    """Service for logging authentication events."""

    @staticmethod
    async def log_event(
        db: AsyncSession,
        event_type: str,
        email: str,
        success: bool,
        user: Optional[User] = None,
        request: Optional[Request] = None,
        failure_reason: Optional[str] = None,
    ) -> None:
        """
        Log an authentication event.

        Args:
            db: Database session
            event_type: Type of event (login, logout, register, etc.)
            email: Email attempted
            success: Whether the event was successful
            user: User object (if available)
            request: FastAPI request object (for IP, user agent, request ID)
            failure_reason: Reason for failure (if applicable)
        """
        # Extract request details
        ip_address = None
        user_agent = None
        request_id = None

        if request:
            # Get IP address (handle proxy headers)
            forwarded = request.headers.get("X-Forwarded-For")
            if forwarded:
                ip_address = forwarded.split(",")[0].strip()
            else:
                ip_address = request.client.host if request.client else None

            # Get user agent
            user_agent = request.headers.get("User-Agent")

            # Get request ID (from our middleware)
            request_id = getattr(request.state, "request_id", None)

        # Create log entry
        log_entry = AuthLog(
            event_type=event_type,
            success=success,
            email=email,
            user_id=user.id if user else None,
            company_id=user.company_id if user else None,
            ip_address=ip_address,
            user_agent=user_agent,
            request_id=request_id,
            failure_reason=failure_reason,
        )

        db.add(log_entry)
        # Don't commit here - let the caller handle transaction

    @staticmethod
    async def log_login(
        db: AsyncSession,
        email: str,
        success: bool,
        user: Optional[User] = None,
        request: Optional[Request] = None,
        failure_reason: Optional[str] = None,
    ) -> None:
        """Log a login attempt."""
        await AuthLogger.log_event(
            db=db,
            event_type="login",
            email=email,
            success=success,
            user=user,
            request=request,
            failure_reason=failure_reason,
        )

    @staticmethod
    async def log_logout(
        db: AsyncSession,
        user: User,
        request: Optional[Request] = None,
    ) -> None:
        """Log a logout event."""
        await AuthLogger.log_event(
            db=db,
            event_type="logout",
            email=user.email,
            success=True,
            user=user,
            request=request,
        )

    @staticmethod
    async def log_register(
        db: AsyncSession,
        email: str,
        success: bool,
        user: Optional[User] = None,
        request: Optional[Request] = None,
        failure_reason: Optional[str] = None,
    ) -> None:
        """Log a registration attempt."""
        await AuthLogger.log_event(
            db=db,
            event_type="register",
            email=email,
            success=success,
            user=user,
            request=request,
            failure_reason=failure_reason,
        )

    @staticmethod
    async def log_password_reset(
        db: AsyncSession,
        email: str,
        success: bool,
        user: Optional[User] = None,
        request: Optional[Request] = None,
    ) -> None:
        """Log a password reset request."""
        await AuthLogger.log_event(
            db=db,
            event_type="password_reset",
            email=email,
            success=success,
            user=user,
            request=request,
        )
