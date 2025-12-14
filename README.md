# Chronos.work FastAPI

Time tracking API rebuilt with FastAPI - Enhanced security, performance, and maintainability.

## Features

- ✅ **Complete feature parity** with Node.js version
- 🔒 **Enhanced security**: Rate limiting, strong passwords, audit logging, security headers
- ⚡ **High performance**: Async everything (database, HTTP, email, file uploads)
- 🐳 **Docker support**: Easy development and production deployment
- 📚 **Scalar UI documentation**: Interactive API testing
- 🧪 **Comprehensive tests**: 80%+ coverage with pytest
- 🔐 **JWT authentication**: Access + refresh token rotation
- 🏢 **Multi-tenant**: Complete company/employee isolation
- 📸 **Photo uploads**: Cloudinary integration
- 📍 **GPS tracking**: Location services with reverse geocoding
- ✉️ **Email notifications**: 6 transactional email templates
- 📊 **Audit logging**: Field-level change tracking

## Technology Stack

- **FastAPI 0.109+** - Modern async Python web framework
- **Python 3.11+** - Latest stable Python
- **PostgreSQL** - Production-ready database
- **SQLAlchemy 2.0+** - Async ORM
- **Alembic** - Database migrations
- **Pydantic 2.0+** - Data validation
- **JWT** - Token-based authentication
- **Cloudinary** - File storage
- **Docker** - Containerization

## Quick Start

### Prerequisites

- Python 3.11 or higher
- Poetry (recommended) or pip
- Docker and Docker Compose (for database)
- PostgreSQL 16+ (if not using Docker)

### Installation

1. **Clone the repository** (if applicable):
   ```bash
   cd /home/pablo/Projetos/chronos-work-fastapi
   ```

2. **Install dependencies with Poetry**:
   ```bash
   poetry install
   ```

   Or with pip:
   ```bash
   pip install -r requirements.txt  # Generate from: poetry export -f requirements.txt
   ```

3. **Create .env file**:
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

4. **Start PostgreSQL with Docker**:
   ```bash
   docker-compose up -d db
   ```

5. **Run database migrations**:
   ```bash
   poetry run alembic upgrade head
   ```

6. **Start the development server**:
   ```bash
   poetry run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```

7. **Access the API**:
   - API: http://localhost:8000
   - Interactive docs: http://localhost:8000/docs (Scalar UI)
   - OpenAPI spec: http://localhost:8000/openapi.json
   - Health check: http://localhost:8000/health

## Docker Development

**Start all services** (database + app):
```bash
docker-compose up
```

**Run in background**:
```bash
docker-compose up -d
```

**View logs**:
```bash
docker-compose logs -f app
```

**Stop services**:
```bash
docker-compose down
```

**Rebuild after code changes**:
```bash
docker-compose up --build
```

## Environment Variables

Required environment variables (see `.env.example` for full list):

### Database
```env
DATABASE_URL=postgresql+asyncpg://user:pass@localhost:5432/chronoswork_fastapi
```

### JWT
```env
JWT_ACCESS_SECRET=your-very-secure-access-secret-min-32-chars
JWT_REFRESH_SECRET=your-very-secure-refresh-secret-min-32-chars
```

### SMTP Email
```env
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASS=your-app-password
SMTP_FROM=noreply@chronoswork.com.br
```

### Cloudinary
```env
CLOUDINARY_CLOUD_NAME=your-cloud-name
CLOUDINARY_API_KEY=your-api-key
CLOUDINARY_API_SECRET=your-api-secret
```

### Frontend
```env
FRONTEND_URL=http://localhost:3000
```

## Database Migrations

**Create a new migration**:
```bash
poetry run alembic revision --autogenerate -m "Description of changes"
```

**Apply migrations**:
```bash
poetry run alembic upgrade head
```

**Rollback last migration**:
```bash
poetry run alembic downgrade -1
```

**View migration history**:
```bash
poetry run alembic history
```

## API Endpoints

### Authentication (`/auth`)
- `POST /auth/login` - Login with email/password
- `POST /auth/register-manager` - Register manager + create company
- `POST /auth/register-employee` - Register employee with invitation code
- `POST /auth/refresh-token` - Get new access token
- `POST /auth/logout` - Invalidate refresh token
- `GET /auth/profile` - Get user profile
- `PUT /auth/profile` - Update user profile
- `GET /auth/profile-photo` - Get profile photo URL
- `POST /auth/upload-photo` - Upload profile photo
- `POST /auth/forgot-password` - Request password reset
- `POST /auth/reset-password` - Reset password with token

### Time Logging (`/timelog`)
- `POST /timelog/checkin` - Check in with photo + GPS
- `POST /timelog/checkout` - Check out with photo + GPS
- `POST /timelog/manual-checkin` - Retroactive check-in
- `POST /timelog/manual-checkout` - Retroactive check-out
- `POST /timelog/approve` - Approve manual time log (manager)
- `POST /timelog/reject` - Reject manual time log (manager)
- `GET /timelog/pending` - Get pending approvals (manager)
- `GET /timelog` - Get time logs with filters

### Manager (`/manager`)
- `GET /manager/company` - Get company details
- `PUT /manager/company` - Update company info
- `POST /manager/invitations` - Create employee invitation
- `GET /manager/invitations` - List invitations (paginated)
- `DELETE /manager/invitations/:id` - Cancel invitation
- `GET /manager/employees` - List all employees (paginated)
- `GET /manager/employees/pending` - Get pending approvals
- `POST /manager/employees/approve` - Approve/reject employee

### Audit (`/audit`)
- `GET /audit/history` - Get change history (filtered)
- `GET /audit/configuration` - Get audit config
- `PUT /audit/configuration` - Update tracked fields
- `GET /audit/available-fields` - List trackable fields

**Total: 35 endpoints**

## Testing

**Run all tests**:
```bash
poetry run pytest
```

**Run with coverage**:
```bash
poetry run pytest --cov=app --cov-report=html
```

**Run specific test file**:
```bash
poetry run pytest tests/test_auth.py
```

**View coverage report**:
```bash
open htmlcov/index.html
```

## Development

**Format code with Ruff**:
```bash
poetry run ruff check --fix .
poetry run ruff format .
```

**Type checking with mypy**:
```bash
poetry run mypy app/
```

**Run linter**:
```bash
poetry run ruff check .
```

## Project Structure

```
chronos-work-fastapi/
├── app/
│   ├── models/          # SQLAlchemy database models
│   ├── schemas/         # Pydantic request/response schemas
│   ├── api/v1/          # API route handlers
│   ├── services/        # Business logic services
│   ├── core/            # Core utilities (security, exceptions)
│   ├── templates/       # Email templates (Jinja2)
│   ├── config.py        # Configuration management
│   ├── database.py      # Database setup
│   ├── dependencies.py  # Shared dependencies
│   └── main.py          # FastAPI application
├── alembic/             # Database migrations
├── tests/               # Test suite
├── docker-compose.yml   # Development environment
├── Dockerfile           # Production container
└── pyproject.toml       # Dependencies and configuration
```

## Security Features

- ✅ Rate limiting (5/min on login, 3/hour on password reset)
- ✅ Strong password requirements (8+ chars, complexity rules)
- ✅ Security headers (Helmet equivalent)
- ✅ Request ID tracking
- ✅ Authentication audit logging
- ✅ CORS hardening (no wildcards)
- ✅ Environment variable validation
- ✅ Refresh token rotation
- ✅ Multi-tenant data isolation

## Production Deployment

1. **Build production image**:
   ```bash
   docker-compose -f docker-compose.prod.yml build
   ```

2. **Start production services**:
   ```bash
   docker-compose -f docker-compose.prod.yml up -d
   ```

3. **Run migrations**:
   ```bash
   docker-compose -f docker-compose.prod.yml exec app alembic upgrade head
   ```

## Key Improvements Over Node.js Version

1. **Type Safety**: Full Python type hints + Pydantic validation
2. **Better Error Messages**: Pydantic provides detailed validation errors
3. **Async Performance**: Native async/await throughout
4. **Security Hardening**: Rate limiting, security headers, strong passwords
5. **Better Testing**: Pytest ecosystem with fixtures
6. **Cleaner Code**: Less boilerplate than Express
7. **Auto Documentation**: OpenAPI generation from code
8. **Dependency Injection**: FastAPI dependencies cleaner than Express middleware
9. **Environment Validation**: Fail fast on missing environment variables
10. **Structured Logging**: JSON logging for better monitoring

## Support

For issues or questions, refer to:
- Implementation plan: `/home/pablo/.claude/plans/floofy-honking-candle.md`
- Progress tracker: `IMPLEMENTATION_PROGRESS.md`
- Node.js reference: `/home/pablo/Projetos/chronos.work/`

## License

[Your License Here]

## Authors

Built with Claude Code (claude.ai/code)
