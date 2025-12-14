"""
Configuration management using Pydantic Settings.
Validates all required environment variables on application startup.
"""

from typing import List

from pydantic import Field, PostgresDsn, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings with environment variable validation."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Database Configuration
    database_url: PostgresDsn = Field(
        ...,
        description="PostgreSQL connection URL with async driver",
    )

    # JWT Configuration
    jwt_access_secret: str = Field(
        ...,
        min_length=32,
        description="Secret key for access token generation (min 32 chars)",
    )
    jwt_refresh_secret: str = Field(
        ...,
        min_length=32,
        description="Secret key for refresh token generation (min 32 chars)",
    )
    access_token_expire_minutes: int = Field(
        default=15,
        description="Access token expiration time in minutes",
    )
    refresh_token_expire_days: int = Field(
        default=7,
        description="Refresh token expiration time in days",
    )
    jwt_algorithm: str = Field(default="HS256", description="JWT encoding algorithm")

    # SMTP Email Configuration
    smtp_host: str = Field(..., description="SMTP server host")
    smtp_port: int = Field(default=587, description="SMTP server port")
    smtp_user: str = Field(..., description="SMTP username")
    smtp_pass: str = Field(..., description="SMTP password")
    smtp_from: str = Field(..., description="From email address")

    # Cloudinary Configuration
    cloudinary_cloud_name: str = Field(..., description="Cloudinary cloud name")
    cloudinary_api_key: str = Field(..., description="Cloudinary API key")
    cloudinary_api_secret: str = Field(..., description="Cloudinary API secret")

    # Frontend Configuration
    frontend_url: str = Field(
        default="http://localhost:3000",
        description="Frontend URL for email links",
    )

    # Server Configuration
    port: int = Field(default=8000, description="Server port")
    host: str = Field(default="0.0.0.0", description="Server host")
    environment: str = Field(default="development", description="Environment name")
    debug: bool = Field(default=True, description="Debug mode")

    # CORS Configuration
    cors_origins: str = Field(
        default="http://localhost:3000,http://localhost:3001,http://localhost:3002",
        description="Comma-separated list of allowed CORS origins",
    )

    # Rate Limiting
    rate_limit_enabled: bool = Field(default=True, description="Enable rate limiting")

    @field_validator("cors_origins")
    @classmethod
    def parse_cors_origins(cls, v: str) -> List[str]:
        """Parse comma-separated CORS origins into a list."""
        return [origin.strip() for origin in v.split(",")]

    @property
    def database_url_str(self) -> str:
        """Get database URL as string for SQLAlchemy."""
        return str(self.database_url)


# Global settings instance
settings = Settings()  # type: ignore
