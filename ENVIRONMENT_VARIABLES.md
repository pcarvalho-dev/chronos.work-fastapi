# Environment Variables Documentation

Complete reference for all environment variables used in Chronos.work FastAPI.

**Last Updated**: 2025-12-13

---

## 📋 Table of Contents

1. [Overview](#overview)
2. [Required Variables](#required-variables)
3. [Optional Variables](#optional-variables)
4. [Environment-Specific Configuration](#environment-specific-configuration)
5. [Security Best Practices](#security-best-practices)
6. [Validation Rules](#validation-rules)
7. [Examples](#examples)

---

## Overview

Chronos.work FastAPI uses environment variables for configuration management with Pydantic Settings validation. All variables are loaded from a `.env` file and validated on application startup.

**Configuration File**: `app/config.py`

**Environment File Locations**:
- Development: `.env`
- Production: `.env.production`
- Testing: `.env.test` (uses in-memory SQLite)

**Key Features**:
- ✅ Automatic validation on startup (fail-fast)
- ✅ Type checking and conversion
- ✅ Required vs. optional variables
- ✅ Default values for optional settings
- ✅ Security validation (min lengths, format checks)

---

## Required Variables

These variables MUST be set or the application will fail to start.

### Database Configuration

#### `DATABASE_URL`
**Type**: PostgreSQL DSN (Data Source Name)
**Required**: Yes
**Description**: PostgreSQL connection URL with asyncpg driver
**Format**: `postgresql+asyncpg://user:password@host:port/database`
**Validation**: Must be a valid PostgreSQL DSN

**Examples**:
```bash
# Development (localhost)
DATABASE_URL=postgresql+asyncpg://chronos_user:chronos_password@localhost:5433/chronoswork_fastapi

# Production (external server)
DATABASE_URL=postgresql+asyncpg://chronos_prod:StrongPass123@db.example.com:5432/chronoswork

# Docker Compose (internal network)
DATABASE_URL=postgresql+asyncpg://chronos_user:chronos_password@db:5432/chronoswork_fastapi

# AWS RDS
DATABASE_URL=postgresql+asyncpg://admin:password@mydb.xxxx.us-east-1.rds.amazonaws.com:5432/chronoswork

# With connection pool settings (optional)
DATABASE_URL=postgresql+asyncpg://user:pass@host:5432/db?pool_size=20&max_overflow=10
```

**Security Notes**:
- Use strong, unique passwords
- Restrict database user permissions (grant only necessary privileges)
- Use SSL connections in production: `?ssl=require`
- Keep credentials out of version control

---

### JWT Configuration

#### `JWT_ACCESS_SECRET`
**Type**: String
**Required**: Yes
**Description**: Secret key for signing access tokens
**Validation**: Minimum 32 characters
**Security**: CRITICAL - Must be random and unique

**Generate**:
```bash
openssl rand -hex 32
```

**Example**:
```bash
JWT_ACCESS_SECRET=a1b2c3d4e5f6g7h8i9j0k1l2m3n4o5p6q7r8s9t0u1v2w3x4y5z6a7b8c9d0e1f2
```

**⚠️ SECURITY WARNING**:
- NEVER use default or weak secrets in production
- Use different secrets for access and refresh tokens
- Generate new secrets for each environment
- Rotate secrets periodically (every 6-12 months)

#### `JWT_REFRESH_SECRET`
**Type**: String
**Required**: Yes
**Description**: Secret key for signing refresh tokens
**Validation**: Minimum 32 characters
**Security**: CRITICAL - Must be different from access secret

**Generate**:
```bash
openssl rand -hex 32
```

**Example**:
```bash
JWT_REFRESH_SECRET=f2e1d0c9b8a7z6y5x4w3v2u1t0s9r8q7p6o5n4m3l2k1j0i9h8g7f6e5d4c3b2a1
```

---

### SMTP Email Configuration

#### `SMTP_HOST`
**Type**: String
**Required**: Yes
**Description**: SMTP server hostname

**Common Providers**:
```bash
# Gmail
SMTP_HOST=smtp.gmail.com

# Outlook/Office 365
SMTP_HOST=smtp.office365.com

# SendGrid
SMTP_HOST=smtp.sendgrid.net

# Amazon SES (us-east-1)
SMTP_HOST=email-smtp.us-east-1.amazonaws.com

# Mailgun
SMTP_HOST=smtp.mailgun.org
```

#### `SMTP_PORT`
**Type**: Integer
**Required**: No (default: 587)
**Description**: SMTP server port

**Common Ports**:
- `587` - TLS/STARTTLS (recommended)
- `465` - SSL (legacy, less common)
- `25` - Unencrypted (not recommended)

**Example**:
```bash
SMTP_PORT=587
```

#### `SMTP_USER`
**Type**: String
**Required**: Yes
**Description**: SMTP authentication username (usually email address)

**Example**:
```bash
SMTP_USER=notifications@chronoswork.com.br
```

#### `SMTP_PASS`
**Type**: String
**Required**: Yes
**Description**: SMTP authentication password

**Security Notes**:
- For Gmail: Use App Password (not your main password)
  - Enable 2FA first
  - Generate at: https://myaccount.google.com/apppasswords
- For other providers: Use service-specific API keys when available

**Example**:
```bash
SMTP_PASS=abcd efgh ijkl mnop  # Gmail App Password format
```

#### `SMTP_FROM`
**Type**: String (Email)
**Required**: Yes
**Description**: "From" email address for all outgoing emails

**Example**:
```bash
SMTP_FROM=noreply@chronoswork.com.br
```

**Best Practices**:
- Use a dedicated "no-reply" address
- Ensure SPF, DKIM, and DMARC records are configured
- Match the domain with `SMTP_USER` when possible

---

### Cloudinary Configuration

#### `CLOUDINARY_CLOUD_NAME`
**Type**: String
**Required**: Yes
**Description**: Your Cloudinary cloud name

**Find It**: Cloudinary Dashboard → Account Details

**Example**:
```bash
CLOUDINARY_CLOUD_NAME=chronoswork
```

#### `CLOUDINARY_API_KEY`
**Type**: String
**Required**: Yes
**Description**: Cloudinary API key

**Find It**: Cloudinary Dashboard → Account Details → API Keys

**Example**:
```bash
CLOUDINARY_API_KEY=123456789012345
```

#### `CLOUDINARY_API_SECRET`
**Type**: String
**Required**: Yes
**Description**: Cloudinary API secret

**Find It**: Cloudinary Dashboard → Account Details → API Keys

**Example**:
```bash
CLOUDINARY_API_SECRET=abcdefghijklmnopqrstuvwxyz123456
```

**Security Notes**:
- Keep API secret confidential
- Rotate keys if compromised
- Use different accounts/keys for dev/prod

---

## Optional Variables

These variables have default values and are optional.

### JWT Token Expiration

#### `ACCESS_TOKEN_EXPIRE_MINUTES`
**Type**: Integer
**Required**: No
**Default**: 15
**Description**: Access token lifetime in minutes

**Examples**:
```bash
# Short-lived (high security)
ACCESS_TOKEN_EXPIRE_MINUTES=15

# Medium (balanced)
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Long-lived (convenience, less secure)
ACCESS_TOKEN_EXPIRE_MINUTES=60
```

**Recommendations**:
- Production: 15-30 minutes
- Development: 30-60 minutes for convenience
- Never exceed 120 minutes

#### `REFRESH_TOKEN_EXPIRE_DAYS`
**Type**: Integer
**Required**: No
**Default**: 7
**Description**: Refresh token lifetime in days

**Examples**:
```bash
# Short-lived
REFRESH_TOKEN_EXPIRE_DAYS=7

# Standard
REFRESH_TOKEN_EXPIRE_DAYS=30

# Long-lived
REFRESH_TOKEN_EXPIRE_DAYS=90
```

**Recommendations**:
- Production: 7-30 days
- Mobile apps: 30-90 days
- Web apps: 7-14 days

#### `JWT_ALGORITHM`
**Type**: String
**Required**: No
**Default**: HS256
**Description**: JWT signing algorithm

**Options**:
- `HS256` - HMAC with SHA-256 (default, symmetric)
- `HS384` - HMAC with SHA-384
- `HS512` - HMAC with SHA-512
- `RS256` - RSA with SHA-256 (asymmetric, more complex setup)

**Example**:
```bash
JWT_ALGORITHM=HS256
```

---

### Frontend Configuration

#### `FRONTEND_URL`
**Type**: String (URL)
**Required**: No
**Default**: http://localhost:3000
**Description**: Frontend application URL for email links

**Examples**:
```bash
# Development
FRONTEND_URL=http://localhost:3000

# Production
FRONTEND_URL=https://app.chronoswork.com.br

# Staging
FRONTEND_URL=https://staging.chronoswork.com.br
```

**Usage**:
- Password reset links
- Email verification links
- Invitation acceptance links
- CORS configuration reference

---

### Server Configuration

#### `PORT`
**Type**: Integer
**Required**: No
**Default**: 8000
**Description**: Server port

**Examples**:
```bash
PORT=8000  # Development
PORT=80    # Production (requires root or reverse proxy)
PORT=8080  # Alternative
```

#### `HOST`
**Type**: String
**Required**: No
**Default**: 0.0.0.0
**Description**: Server bind address

**Options**:
- `0.0.0.0` - Listen on all interfaces (Docker, production)
- `127.0.0.1` - Localhost only (local development)
- Specific IP - Bind to specific interface

**Example**:
```bash
HOST=0.0.0.0
```

#### `ENVIRONMENT`
**Type**: String
**Required**: No
**Default**: development
**Description**: Environment name

**Options**:
- `development` - Development mode
- `production` - Production mode
- `staging` - Staging environment
- `testing` - Test environment

**Example**:
```bash
ENVIRONMENT=production
```

**Effects**:
- Logging level
- Error detail visibility
- Performance optimizations

#### `DEBUG`
**Type**: Boolean
**Required**: No
**Default**: True
**Description**: Enable debug mode

**Examples**:
```bash
DEBUG=True   # Development
DEBUG=False  # Production
```

**⚠️ SECURITY WARNING**:
- ALWAYS set `DEBUG=False` in production
- Debug mode exposes sensitive information in error messages
- Debug mode may have performance impact

---

### CORS Configuration

#### `CORS_ORIGINS`
**Type**: String (comma-separated URLs)
**Required**: No
**Default**: http://localhost:3000,http://localhost:3001,http://localhost:3002
**Description**: Allowed CORS origins

**Examples**:
```bash
# Development (multiple local ports)
CORS_ORIGINS=http://localhost:3000,http://localhost:3001,http://localhost:8080

# Production (specific domains only, NO wildcards)
CORS_ORIGINS=https://app.chronoswork.com.br,https://www.chronoswork.com.br

# Staging
CORS_ORIGINS=https://staging.chronoswork.com.br
```

**⚠️ SECURITY WARNING**:
- NEVER use `*` wildcard in production
- Only list trusted domains
- Use HTTPS in production
- Match exact protocol and port

---

### Rate Limiting

#### `RATE_LIMIT_ENABLED`
**Type**: Boolean
**Required**: No
**Default**: True
**Description**: Enable/disable rate limiting

**Examples**:
```bash
RATE_LIMIT_ENABLED=True   # Production (recommended)
RATE_LIMIT_ENABLED=False  # Development/testing only
```

**Note**: Rate limits are configured in `app/core/rate_limit.py`:
- Login: 5/minute
- Registration: 3/hour
- Password reset: 3/hour
- Upload: 10/minute
- Default: 100/minute

---

## Environment-Specific Configuration

### Development Environment (.env)

```env
# Environment
ENVIRONMENT=development
DEBUG=True

# Server
HOST=0.0.0.0
PORT=8000

# Database
DATABASE_URL=postgresql+asyncpg://chronos_user:chronos_password@localhost:5433/chronoswork_fastapi

# JWT (can use weaker secrets for dev)
JWT_ACCESS_SECRET=dev-access-secret-min-32-characters-change-this
JWT_REFRESH_SECRET=dev-refresh-secret-min-32-characters-change-this
ACCESS_TOKEN_EXPIRE_MINUTES=60
REFRESH_TOKEN_EXPIRE_DAYS=30

# SMTP (test credentials)
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=dev@example.com
SMTP_PASS=dev-app-password
SMTP_FROM=noreply@localhost

# Cloudinary (test account)
CLOUDINARY_CLOUD_NAME=dev-cloud
CLOUDINARY_API_KEY=123456789
CLOUDINARY_API_SECRET=dev-secret

# Frontend
FRONTEND_URL=http://localhost:3000

# CORS (permissive for development)
CORS_ORIGINS=http://localhost:3000,http://localhost:3001,http://localhost:8080

# Rate Limiting (optional for dev)
RATE_LIMIT_ENABLED=False
```

### Production Environment (.env.production)

```env
# Environment
ENVIRONMENT=production
DEBUG=False

# Server
HOST=0.0.0.0
PORT=8000

# Database (use strong password and SSL)
DATABASE_URL=postgresql+asyncpg://chronos_prod:STRONG_RANDOM_PASSWORD@db.internal:5432/chronoswork?ssl=require

# JWT (MUST be strong, random, unique)
JWT_ACCESS_SECRET=GENERATE_WITH_openssl_rand_-hex_32
JWT_REFRESH_SECRET=DIFFERENT_GENERATE_WITH_openssl_rand_-hex_32
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7

# SMTP (production credentials)
SMTP_HOST=smtp.sendgrid.net
SMTP_PORT=587
SMTP_USER=apikey
SMTP_PASS=SG.ACTUAL_SENDGRID_API_KEY
SMTP_FROM=noreply@chronoswork.com.br

# Cloudinary (production account)
CLOUDINARY_CLOUD_NAME=chronoswork-prod
CLOUDINARY_API_KEY=987654321098765
CLOUDINARY_API_SECRET=ACTUAL_PRODUCTION_SECRET

# Frontend
FRONTEND_URL=https://app.chronoswork.com.br

# CORS (strict - only production domains)
CORS_ORIGINS=https://app.chronoswork.com.br,https://www.chronoswork.com.br

# Rate Limiting
RATE_LIMIT_ENABLED=True
```

### Testing Environment (.env.test)

```env
# Environment
ENVIRONMENT=testing
DEBUG=False

# Server
HOST=127.0.0.1
PORT=8001

# Database (in-memory SQLite for tests)
DATABASE_URL=sqlite+aiosqlite:///:memory:

# JWT (test secrets)
JWT_ACCESS_SECRET=test-access-secret-min-32-chars
JWT_REFRESH_SECRET=test-refresh-secret-min-32-chars
ACCESS_TOKEN_EXPIRE_MINUTES=15
REFRESH_TOKEN_EXPIRE_DAYS=1

# SMTP (mock - no real emails sent)
SMTP_HOST=localhost
SMTP_PORT=1025
SMTP_USER=test@test.com
SMTP_PASS=test
SMTP_FROM=test@test.com

# Cloudinary (mock)
CLOUDINARY_CLOUD_NAME=test
CLOUDINARY_API_KEY=test
CLOUDINARY_API_SECRET=test

# Frontend
FRONTEND_URL=http://localhost:3000

# CORS
CORS_ORIGINS=http://localhost:3000

# Rate Limiting (disabled for tests)
RATE_LIMIT_ENABLED=False
```

---

## Security Best Practices

### Secrets Management

1. **Never commit secrets to Git**
   - Add `.env*` to `.gitignore` (except `.env.example`)
   - Use `.env.example` as a template only

2. **Use strong, random secrets**
   ```bash
   # Generate JWT secrets
   openssl rand -hex 32

   # Generate database password
   openssl rand -base64 24
   ```

3. **Rotate secrets regularly**
   - JWT secrets: Every 6-12 months
   - Database passwords: Every 3-6 months
   - API keys: When compromised or annually

4. **Use environment-specific secrets**
   - Different secrets for dev/staging/production
   - Never reuse production secrets in other environments

5. **Store secrets securely**
   - Use secret management tools (AWS Secrets Manager, HashiCorp Vault)
   - Encrypt `.env.production` if stored in repo
   - Use CI/CD secret injection

### Environment Files Security

```bash
# Set proper permissions (Unix/Linux)
chmod 600 .env
chmod 600 .env.production

# Verify .gitignore excludes .env files
git check-ignore .env
```

---

## Validation Rules

The application validates all environment variables on startup using Pydantic Settings.

### Validation Failures

**Application will fail to start if**:
- Required variable is missing
- Variable type is incorrect
- String length requirements not met (JWT secrets < 32 chars)
- Invalid format (malformed DATABASE_URL)

**Example Error**:
```
pydantic_core._pydantic_core.ValidationError: 1 validation error for Settings
jwt_access_secret
  String should have at least 32 characters [type=string_too_short, input_value='short-secret', input_type=str]
```

### Custom Validators

The application includes custom validators for:

1. **CORS Origins Parsing**
   - Splits comma-separated string into list
   - Trims whitespace from each origin

2. **Database URL**
   - Validates PostgreSQL DSN format
   - Ensures asyncpg driver is specified

---

## Examples

### Complete Development .env

```env
# ==============================================
# Chronos.work FastAPI - Development Environment
# ==============================================

# Environment Configuration
ENVIRONMENT=development
DEBUG=True
HOST=0.0.0.0
PORT=8000

# Database Configuration
DATABASE_URL=postgresql+asyncpg://chronos_user:chronos_password@localhost:5433/chronoswork_fastapi

# JWT Configuration (generate: openssl rand -hex 32)
JWT_ACCESS_SECRET=a1b2c3d4e5f6g7h8i9j0k1l2m3n4o5p6q7r8s9t0u1v2w3x4y5z6a7b8c9d0e1f2
JWT_REFRESH_SECRET=f2e1d0c9b8a7z6y5x4w3v2u1t0s9r8q7p6o5n4m3l2k1j0i9h8g7f6e5d4c3b2a1
ACCESS_TOKEN_EXPIRE_MINUTES=60
REFRESH_TOKEN_EXPIRE_DAYS=30
JWT_ALGORITHM=HS256

# SMTP Email Configuration (Gmail example)
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASS=your-app-password
SMTP_FROM=noreply@chronoswork.local

# Cloudinary Configuration
CLOUDINARY_CLOUD_NAME=your-cloud-name
CLOUDINARY_API_KEY=your-api-key
CLOUDINARY_API_SECRET=your-api-secret

# Frontend Configuration
FRONTEND_URL=http://localhost:3000

# CORS Configuration
CORS_ORIGINS=http://localhost:3000,http://localhost:3001,http://localhost:3002

# Rate Limiting
RATE_LIMIT_ENABLED=True
```

### Minimal Production .env.production

```env
# Production - Chronos.work FastAPI
ENVIRONMENT=production
DEBUG=False
DATABASE_URL=postgresql+asyncpg://user:SECURE_PASS@db:5432/chronoswork?ssl=require
JWT_ACCESS_SECRET=GENERATE_STRONG_SECRET_32_CHARS_MIN
JWT_REFRESH_SECRET=DIFFERENT_STRONG_SECRET_32_CHARS_MIN
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7
SMTP_HOST=smtp.sendgrid.net
SMTP_PORT=587
SMTP_USER=apikey
SMTP_PASS=SG.YOUR_API_KEY
SMTP_FROM=noreply@chronoswork.com.br
CLOUDINARY_CLOUD_NAME=chronoswork-prod
CLOUDINARY_API_KEY=987654321
CLOUDINARY_API_SECRET=PRODUCTION_SECRET
FRONTEND_URL=https://app.chronoswork.com.br
CORS_ORIGINS=https://app.chronoswork.com.br
RATE_LIMIT_ENABLED=True
```

---

## Troubleshooting

### Common Issues

**Issue**: Application fails to start with validation error
```
Solution: Check that all required variables are set and meet validation requirements
```

**Issue**: Database connection fails
```
Solution: Verify DATABASE_URL format and credentials
Test: psql "postgresql://user:pass@host:port/db"
```

**Issue**: Emails not sending
```
Solution: Check SMTP credentials and firewall allows port 587
Test: Use a tool like smtp-cli to test SMTP connection
```

**Issue**: CORS errors in browser
```
Solution: Verify CORS_ORIGINS includes the frontend URL with correct protocol and port
```

**Issue**: JWT tokens invalid
```
Solution: Ensure JWT secrets haven't changed (tokens become invalid if secrets change)
```

---

## Reference

- **Configuration File**: `app/config.py`
- **Example File**: `.env.example`
- **Pydantic Settings Docs**: https://docs.pydantic.dev/latest/concepts/pydantic_settings/
- **PostgreSQL DSN Format**: https://www.postgresql.org/docs/current/libpq-connect.html#LIBPQ-CONNSTRING

---

**Last Updated**: 2025-12-13
**Version**: 1.0.0
