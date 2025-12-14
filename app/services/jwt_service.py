"""
JWT token generation and verification service.
Compatible with the Node.js version using the same secrets and algorithms.
"""

from datetime import datetime, timedelta
from typing import Dict

from jose import JWTError, jwt

from app.config import settings


class TokenPayload:
    """JWT token payload structure."""

    def __init__(self, user_id: int, email: str):
        self.user_id = user_id
        self.email = email


class JwtService:
    """Service for JWT token operations."""

    @staticmethod
    def generate_access_token(user_id: int, email: str) -> str:
        """
        Generate an access token (15 minutes expiry).

        Args:
            user_id: User's database ID
            email: User's email address

        Returns:
            JWT access token string

        Example:
            >>> token = JwtService.generate_access_token(1, "user@example.com")
        """
        payload = {
            "userId": user_id,  # Use camelCase for compatibility with Node.js
            "email": email,
            "exp": datetime.utcnow()
            + timedelta(minutes=settings.access_token_expire_minutes),
            "iat": datetime.utcnow(),
        }
        return jwt.encode(payload, settings.jwt_access_secret, algorithm=settings.jwt_algorithm)

    @staticmethod
    def generate_refresh_token(user_id: int, email: str) -> str:
        """
        Generate a refresh token (7 days expiry).

        Args:
            user_id: User's database ID
            email: User's email address

        Returns:
            JWT refresh token string

        Example:
            >>> token = JwtService.generate_refresh_token(1, "user@example.com")
        """
        payload = {
            "userId": user_id,  # Use camelCase for compatibility with Node.js
            "email": email,
            "exp": datetime.utcnow() + timedelta(days=settings.refresh_token_expire_days),
            "iat": datetime.utcnow(),
        }
        return jwt.encode(payload, settings.jwt_refresh_secret, algorithm=settings.jwt_algorithm)

    @staticmethod
    def verify_access_token(token: str) -> Dict[str, any]:
        """
        Verify and decode an access token.

        Args:
            token: JWT access token to verify

        Returns:
            Decoded token payload

        Raises:
            JWTError: If token is invalid or expired

        Example:
            >>> payload = JwtService.verify_access_token(token)
            >>> user_id = payload["userId"]
        """
        try:
            payload = jwt.decode(
                token, settings.jwt_access_secret, algorithms=[settings.jwt_algorithm]
            )
            return payload
        except JWTError as e:
            raise ValueError("Invalid or expired access token") from e

    @staticmethod
    def verify_refresh_token(token: str) -> Dict[str, any]:
        """
        Verify and decode a refresh token.

        Args:
            token: JWT refresh token to verify

        Returns:
            Decoded token payload

        Raises:
            JWTError: If token is invalid or expired

        Example:
            >>> payload = JwtService.verify_refresh_token(token)
            >>> user_id = payload["userId"]
        """
        try:
            payload = jwt.decode(
                token, settings.jwt_refresh_secret, algorithms=[settings.jwt_algorithm]
            )
            return payload
        except JWTError as e:
            raise ValueError("Invalid or expired refresh token") from e

    @staticmethod
    def generate_tokens(user_id: int, email: str) -> Dict[str, str]:
        """
        Generate both access and refresh tokens.

        Args:
            user_id: User's database ID
            email: User's email address

        Returns:
            Dictionary containing accessToken and refreshToken

        Example:
            >>> tokens = JwtService.generate_tokens(1, "user@example.com")
            >>> access_token = tokens["accessToken"]
            >>> refresh_token = tokens["refreshToken"]
        """
        return {
            "accessToken": JwtService.generate_access_token(user_id, email),
            "refreshToken": JwtService.generate_refresh_token(user_id, email),
        }
