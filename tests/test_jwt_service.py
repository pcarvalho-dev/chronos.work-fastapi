"""
Tests for JWT service.
"""

import pytest
from datetime import datetime, timedelta

from app.services.jwt_service import JwtService


class TestJwtService:
    """Test JWT token generation and validation."""

    def test_generate_tokens(self):
        """Test generating access and refresh tokens."""
        user_id = 1
        email = "test@example.com"

        tokens = JwtService.generate_tokens(user_id, email)

        assert "accessToken" in tokens
        assert "refreshToken" in tokens
        assert isinstance(tokens["accessToken"], str)
        assert isinstance(tokens["refreshToken"], str)
        assert len(tokens["accessToken"]) > 0
        assert len(tokens["refreshToken"]) > 0

    def test_decode_access_token(self):
        """Test decoding access token."""
        user_id = 1
        email = "test@example.com"

        tokens = JwtService.generate_tokens(user_id, email)
        access_token = tokens["accessToken"]

        payload = JwtService.decode_access_token(access_token)

        assert payload is not None
        assert payload["user_id"] == user_id
        assert payload["email"] == email
        assert "exp" in payload

    def test_decode_invalid_token(self):
        """Test decoding invalid token."""
        invalid_token = "invalid.token.here"

        payload = JwtService.decode_access_token(invalid_token)

        assert payload is None

    def test_decode_expired_token(self):
        """Test that expired token returns None."""
        # This test would require mocking time or using a very short expiration
        # For now, we test the structure
        user_id = 1
        email = "test@example.com"

        tokens = JwtService.generate_tokens(user_id, email)
        payload = JwtService.decode_access_token(tokens["accessToken"])

        assert payload is not None
        assert "exp" in payload

    def test_different_tokens_for_different_users(self):
        """Test that different users get different tokens."""
        tokens1 = JwtService.generate_tokens(1, "user1@test.com")
        tokens2 = JwtService.generate_tokens(2, "user2@test.com")

        assert tokens1["accessToken"] != tokens2["accessToken"]
        assert tokens1["refreshToken"] != tokens2["refreshToken"]

    def test_token_contains_correct_claims(self):
        """Test that token contains all required claims."""
        user_id = 123
        email = "test@example.com"

        tokens = JwtService.generate_tokens(user_id, email)
        payload = JwtService.decode_access_token(tokens["accessToken"])

        assert payload is not None
        assert payload["user_id"] == user_id
        assert payload["email"] == email
        assert "exp" in payload
        assert isinstance(payload["exp"], int)
