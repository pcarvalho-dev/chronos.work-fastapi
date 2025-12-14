"""
Chronos.work FastAPI Application.
Main entry point with app configuration, middleware, and route registration.
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.openapi.utils import get_openapi
from fastapi.responses import HTMLResponse, JSONResponse
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded

from app.config import settings
from app.core.exceptions import generic_exception_handler, http_exception_handler
from app.core.rate_limit import limiter
from app.core.request_id import RequestIDMiddleware
from app.core.security_headers import SecurityHeadersMiddleware
from app.database import close_db, init_db

# Import routers
from app.api.v1 import audit, auth, manager, timelog


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan context manager.
    Handles startup and shutdown events.
    """
    # Startup
    print("🚀 Starting Chronos.work FastAPI...")
    print(f"📊 Environment: {settings.environment}")
    print(f"🔒 Debug mode: {settings.debug}")

    # Initialize database (for development, use Alembic for production)
    if settings.environment == "development":
        await init_db()
        print("✅ Database initialized")

    yield

    # Shutdown
    print("👋 Shutting down Chronos.work FastAPI...")
    await close_db()
    print("✅ Database connections closed")


# Create FastAPI application
app = FastAPI(
    title="Chronos.work API",
    version="1.0.0",
    description="Time tracking system with multi-tenant support - Built with FastAPI",
    docs_url=None,  # Disable default Swagger UI
    redoc_url=None,  # Disable ReDoc
    lifespan=lifespan,
)

# Add rate limiter state
app.state.limiter = limiter

# Security Middlewares (order matters - first added is executed last)
app.add_middleware(SecurityHeadersMiddleware)
app.add_middleware(RequestIDMiddleware)

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "PATCH", "OPTIONS"],
    allow_headers=["*"],
    expose_headers=["X-Request-ID"],
)

# Exception Handlers
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
app.add_exception_handler(HTTPException, http_exception_handler)
app.add_exception_handler(Exception, generic_exception_handler)


# Custom OpenAPI Schema
def custom_openapi():
    """
    Custom OpenAPI schema with security definitions.
    """
    if app.openapi_schema:
        return app.openapi_schema

    openapi_schema = get_openapi(
        title="Chronos.work API",
        version="1.0.0",
        description="""
# Chronos.work Time Tracking API

**Built with FastAPI** - Enhanced security, performance, and maintainability.

## Features

- 🔐 **JWT Authentication** - Access + Refresh token rotation
- 🏢 **Multi-tenant** - Complete company/employee isolation
- 📸 **Photo Uploads** - Cloudinary integration
- 📍 **GPS Tracking** - Location services with reverse geocoding
- ✉️ **Email Notifications** - Transactional emails
- 📊 **Audit Logging** - Field-level change tracking
- 🔒 **Security** - Rate limiting, strong passwords, security headers

## Authentication

All protected endpoints require a JWT access token in the Authorization header:

```
Authorization: Bearer <access_token>
```

Tokens are obtained from the `/auth/login` endpoint and can be refreshed using `/auth/refresh-token`.

## Multi-tenant Isolation

All data is isolated by company. Users can only access data from their own company.

## Rate Limiting

- Login: 5 requests per minute
- Password reset: 3 requests per hour
- API endpoints: 100 requests per minute
        """,
        routes=app.routes,
    )

    # Add security scheme for JWT
    openapi_schema["components"]["securitySchemes"] = {
        "bearerAuth": {
            "type": "http",
            "scheme": "bearer",
            "bearerFormat": "JWT",
            "description": "Enter your JWT access token",
        }
    }

    # Add security to all endpoints by default
    for path in openapi_schema["paths"].values():
        for operation in path.values():
            if isinstance(operation, dict) and "security" not in operation:
                # Skip login and registration endpoints
                if operation.get("operationId") not in [
                    "login",
                    "register_manager",
                    "register_employee",
                    "forgot_password",
                    "reset_password",
                    "health_check",
                ]:
                    operation["security"] = [{"bearerAuth": []}]

    app.openapi_schema = openapi_schema
    return app.openapi_schema


app.openapi = custom_openapi


# Scalar UI Documentation
@app.get("/docs", response_class=HTMLResponse, include_in_schema=False)
async def scalar_docs():
    """
    Scalar UI interactive API documentation.
    Same UI as the Node.js version for consistency.
    """
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Chronos.work API Documentation</title>
        <meta charset="utf-8" />
        <meta name="viewport" content="width=device-width, initial-scale=1" />
        <style>
            body {
                margin: 0;
                padding: 0;
            }
        </style>
    </head>
    <body>
        <script
            id="api-reference"
            data-url="/openapi.json"
            data-configuration='{
                "theme": "purple",
                "layout": "modern",
                "defaultOpenAllTags": false,
                "showSidebar": true,
                "searchHotKey": "k"
            }'
        ></script>
        <script src="https://cdn.jsdelivr.net/npm/@scalar/api-reference"></script>
    </body>
    </html>
    """


# Health Check Endpoint
@app.get("/health", tags=["System"])
async def health_check():
    """
    Health check endpoint.

    Returns:
        Status of the application
    """
    return {
        "status": "ok",
        "service": "chronos-work-fastapi",
        "version": "1.0.0",
        "environment": settings.environment,
    }


# OpenAPI JSON endpoint
@app.get("/openapi.json", include_in_schema=False)
async def get_openapi_json():
    """
    Get OpenAPI specification as JSON.
    """
    return app.openapi()


# Root Endpoint
@app.get("/", tags=["System"])
async def root():
    """
    Root endpoint with API information.
    """
    return {
        "message": "Chronos.work API - FastAPI Version",
        "version": "1.0.0",
        "documentation": f"http://{settings.host}:{settings.port}/docs",
        "openapi_spec": f"http://{settings.host}:{settings.port}/openapi.json",
    }


# Register API Routers
app.include_router(auth.router, prefix="/auth", tags=["Authentication"])
app.include_router(timelog.router, prefix="/timelog", tags=["Time Tracking"])
app.include_router(manager.router, prefix="/manager", tags=["Manager"])
app.include_router(audit.router, prefix="/audit", tags=["Audit"])


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug,
        log_level="info" if settings.debug else "warning",
    )
