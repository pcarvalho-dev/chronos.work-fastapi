"""
Rate limiting configuration for API endpoints.
"""

from slowapi import Limiter
from slowapi.util import get_remote_address

# Create limiter instance
limiter = Limiter(key_func=get_remote_address)

# Rate limit configurations
RATE_LIMITS = {
    "default": "100/minute",  # Default for all endpoints
    "login": "5/minute",  # Login attempts
    "password_reset": "3/hour",  # Password reset requests
    "register": "3/hour",  # Registration attempts
    "upload": "10/minute",  # File uploads
}
