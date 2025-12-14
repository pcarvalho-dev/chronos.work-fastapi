# Deployment Guide - Chronos.work FastAPI

Complete guide for deploying Chronos.work to production environments.

---

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [Environment Setup](#environment-setup)
3. [Docker Deployment](#docker-deployment)
4. [Cloud Platform Deployment](#cloud-platform-deployment)
5. [Database Setup](#database-setup)
6. [Security Checklist](#security-checklist)
7. [Monitoring & Logging](#monitoring--logging)
8. [Performance Optimization](#performance-optimization)
9. [Backup & Recovery](#backup--recovery)
10. [Troubleshooting](#troubleshooting)

---

## Prerequisites

### Required Software

- **Python**: 3.11 or higher
- **PostgreSQL**: 16 or higher
- **Docker**: 24.0 or higher (optional)
- **Poetry**: 1.7 or higher (or pip)

### External Services

- **SMTP Server**: For email notifications
- **Cloudinary Account**: For photo storage
- **SSL Certificate**: For HTTPS (production)

---

## Environment Setup

### 1. Create Production Environment File

```bash
cp .env.example .env
```

### 2. Configure Environment Variables

**Required Variables**:

```env
# Environment
ENVIRONMENT=production
DEBUG=false

# Server
HOST=0.0.0.0
PORT=8000

# Database (PostgreSQL)
DATABASE_URL=postgresql+asyncpg://user:password@localhost:5432/chronoswork

# JWT Secrets (MUST be strong and unique)
JWT_ACCESS_SECRET=your-very-secure-access-secret-min-32-chars-CHANGE-THIS
JWT_REFRESH_SECRET=your-very-secure-refresh-secret-min-32-chars-CHANGE-THIS

# SMTP Email
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASS=your-app-password
SMTP_FROM=noreply@yourdomain.com

# Cloudinary
CLOUDINARY_CLOUD_NAME=your-cloud-name
CLOUDINARY_API_KEY=your-api-key
CLOUDINARY_API_SECRET=your-api-secret

# Frontend URL
FRONTEND_URL=https://yourdomain.com

# CORS Origins (comma-separated, no wildcards in production)
CORS_ORIGINS=https://yourdomain.com,https://www.yourdomain.com
```

**⚠️ SECURITY WARNING**:
- Never use default JWT secrets in production
- Generate strong random secrets: `openssl rand -hex 32`
- Never commit `.env` file to version control
- Restrict CORS origins to your actual domains

---

## Docker Deployment

### Option 1: Docker Compose (Recommended)

**1. Build and Start Services**:

```bash
# Production build
docker-compose -f docker-compose.prod.yml up -d --build
```

**2. Run Database Migrations**:

```bash
docker-compose -f docker-compose.prod.yml exec app poetry run alembic upgrade head
```

**3. Check Logs**:

```bash
docker-compose -f docker-compose.prod.yml logs -f app
```

**4. Stop Services**:

```bash
docker-compose -f docker-compose.prod.yml down
```

### Option 2: Docker Only

**1. Build Image**:

```bash
docker build -t chronos-work-fastapi:latest .
```

**2. Run Container**:

```bash
docker run -d \
  --name chronos-work-api \
  -p 8000:8000 \
  --env-file .env \
  chronos-work-fastapi:latest
```

**3. Run Migrations**:

```bash
docker exec chronos-work-api poetry run alembic upgrade head
```

---

## Cloud Platform Deployment

### AWS (EC2 + RDS)

**1. Setup RDS PostgreSQL**:
- Create RDS PostgreSQL instance (16.x)
- Configure security groups
- Note connection string

**2. Setup EC2 Instance**:

```bash
# Install dependencies
sudo apt update
sudo apt install -y python3.11 python3-pip postgresql-client

# Install Poetry
curl -sSL https://install.python-poetry.org | python3 -

# Clone repository
git clone <your-repo-url>
cd chronos-work-fastapi

# Install dependencies
poetry install --no-dev

# Configure environment
cp .env.example .env
nano .env  # Edit with production values

# Run migrations
poetry run alembic upgrade head

# Start with systemd (see below)
```

**3. Create Systemd Service**:

```ini
# /etc/systemd/system/chronos-work.service
[Unit]
Description=Chronos.work FastAPI Application
After=network.target

[Service]
Type=simple
User=ubuntu
WorkingDirectory=/home/ubuntu/chronos-work-fastapi
Environment="PATH=/home/ubuntu/.local/bin:/usr/local/bin:/usr/bin:/bin"
ExecStart=/home/ubuntu/.local/bin/poetry run uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
Restart=always

[Install]
WantedBy=multi-user.target
```

**4. Enable and Start**:

```bash
sudo systemctl daemon-reload
sudo systemctl enable chronos-work
sudo systemctl start chronos-work
sudo systemctl status chronos-work
```

**5. Setup Nginx Reverse Proxy**:

```nginx
# /etc/nginx/sites-available/chronos-work
server {
    listen 80;
    server_name api.yourdomain.com;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

**6. Enable SSL with Certbot**:

```bash
sudo apt install -y certbot python3-certbot-nginx
sudo certbot --nginx -d api.yourdomain.com
```

### Google Cloud Platform (Cloud Run)

**1. Create Dockerfile.cloudrun**:

```dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install Poetry
RUN pip install poetry

# Copy dependency files
COPY pyproject.toml poetry.lock ./

# Install dependencies
RUN poetry config virtualenvs.create false && \
    poetry install --no-dev --no-interaction --no-ansi

# Copy application
COPY . .

# Run migrations and start
CMD poetry run alembic upgrade head && \
    poetry run uvicorn app.main:app --host 0.0.0.0 --port $PORT
```

**2. Deploy**:

```bash
gcloud run deploy chronos-work \
  --source . \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --set-env-vars ENVIRONMENT=production
```

### Heroku

**1. Create Procfile**:

```
web: poetry run alembic upgrade head && poetry run uvicorn app.main:app --host 0.0.0.0 --port $PORT
```

**2. Deploy**:

```bash
heroku create chronos-work-api
heroku addons:create heroku-postgresql:standard-0
heroku config:set ENVIRONMENT=production
heroku config:set JWT_ACCESS_SECRET=<secret>
# ... set other env vars
git push heroku main
```

---

## Database Setup

### PostgreSQL Production Setup

**1. Create Database and User**:

```sql
CREATE DATABASE chronoswork;
CREATE USER chronos_user WITH PASSWORD 'strong_password';
GRANT ALL PRIVILEGES ON DATABASE chronoswork TO chronos_user;
```

**2. Configure Connection Pooling** (recommended):

```env
# Use PgBouncer or similar
DATABASE_URL=postgresql+asyncpg://chronos_user:password@localhost:6432/chronoswork
```

**3. Run Migrations**:

```bash
poetry run alembic upgrade head
```

**4. Verify Tables**:

```bash
poetry run alembic current
```

---

## Security Checklist

### Pre-Deployment

- [ ] Change all default secrets in `.env`
- [ ] Enable HTTPS (SSL/TLS certificate)
- [ ] Configure CORS for production domains only
- [ ] Review and update `CORS_ORIGINS`
- [ ] Disable DEBUG mode (`DEBUG=false`)
- [ ] Set `ENVIRONMENT=production`
- [ ] Review security headers in `SecurityHeadersMiddleware`
- [ ] Enable HSTS header (uncomment in `security_headers.py`)

### Post-Deployment

- [ ] Test all authentication flows
- [ ] Verify rate limiting is working
- [ ] Check security headers with: https://securityheaders.com
- [ ] Run security audit: `poetry run bandit -r app/`
- [ ] Test multi-tenant isolation
- [ ] Verify file upload limits
- [ ] Check database backups are running

### Ongoing

- [ ] Monitor authentication logs (`auth_log` table)
- [ ] Review failed login attempts
- [ ] Update dependencies regularly: `poetry update`
- [ ] Monitor rate limit violations
- [ ] Check for SQL injection attempts
- [ ] Review audit logs for suspicious activity

---

## Monitoring & Logging

### Application Logs

**View Logs** (Docker):

```bash
docker-compose -f docker-compose.prod.yml logs -f app
```

**View Logs** (Systemd):

```bash
journalctl -u chronos-work -f
```

### Database Monitoring

Monitor these tables for security:
- `auth_log` - Authentication attempts
- `user_movement_history` - Data changes
- `user_check_in` - Time tracking activity

**Check Failed Logins**:

```sql
SELECT * FROM auth_log
WHERE success = false
AND event_type = 'login'
ORDER BY created_at DESC
LIMIT 100;
```

**Check Recent Changes**:

```sql
SELECT * FROM user_movement_history
ORDER BY created_at DESC
LIMIT 50;
```

### Health Monitoring

**Health Check Endpoint**:

```bash
curl https://api.yourdomain.com/health
```

**Expected Response**:

```json
{
  "status": "ok",
  "service": "chronos-work-fastapi",
  "version": "1.0.0",
  "environment": "production"
}
```

---

## Performance Optimization

### Application Level

**1. Use Multiple Workers**:

```bash
uvicorn app.main:app --workers 4 --host 0.0.0.0 --port 8000
```

**Workers Formula**: `(2 x CPU cores) + 1`

**2. Enable Connection Pooling**:

Configure PostgreSQL connection pool in `database.py`:

```python
engine = create_async_engine(
    settings.database_url,
    pool_size=20,
    max_overflow=0,
    pool_pre_ping=True,
)
```

**3. Cache Static Content** (Nginx):

```nginx
location /static {
    expires 30d;
    add_header Cache-Control "public, immutable";
}
```

### Database Level

**1. Create Indexes** (already included in migrations):

```sql
-- Verify indexes exist
SELECT tablename, indexname FROM pg_indexes
WHERE schemaname = 'public';
```

**2. Analyze Query Performance**:

```sql
EXPLAIN ANALYZE SELECT * FROM user WHERE email = 'test@example.com';
```

**3. Regular Maintenance**:

```sql
VACUUM ANALYZE;
REINDEX DATABASE chronoswork;
```

---

## Backup & Recovery

### Database Backups

**Automated Backups** (daily):

```bash
# Backup script (/usr/local/bin/backup-chronos.sh)
#!/bin/bash
DATE=$(date +%Y%m%d_%H%M%S)
BACKUP_DIR="/backups/chronoswork"
pg_dump chronoswork > "$BACKUP_DIR/chronos_$DATE.sql"
# Keep last 30 days
find $BACKUP_DIR -mtime +30 -delete
```

**Cron Job**:

```cron
0 2 * * * /usr/local/bin/backup-chronos.sh
```

**Restore from Backup**:

```bash
psql chronoswork < /backups/chronoswork/chronos_20251213.sql
```

### Application Backup

Backup these directories:
- `/home/ubuntu/chronos-work-fastapi/.env` (encrypted!)
- Cloudinary configuration (account credentials)
- Email templates (if customized)

---

## Troubleshooting

### Application Won't Start

**Check Logs**:

```bash
docker-compose logs app
# or
journalctl -u chronos-work -n 100
```

**Common Issues**:
- Database connection failed → Check `DATABASE_URL`
- Missing environment variables → Check `.env` file
- Port already in use → Change `PORT` in `.env`

### Database Connection Issues

**Test Connection**:

```bash
psql postgresql://user:password@localhost:5432/chronoswork
```

**Check Credentials**:
- Username/password correct?
- Database exists?
- User has permissions?

### Rate Limiting Too Strict

**Adjust Limits** in `app/core/rate_limit.py`:

```python
RATE_LIMITS = {
    "login": "10/minute",  # Increased from 5
    # ...
}
```

**Clear Rate Limit** (restart app):

```bash
docker-compose restart app
```

### Migration Issues

**Check Current Version**:

```bash
poetry run alembic current
```

**Show History**:

```bash
poetry run alembic history
```

**Force Migration** (if stuck):

```bash
poetry run alembic stamp head
poetry run alembic upgrade head
```

---

## Production Checklist

### Before Launch

- [ ] All environment variables configured
- [ ] Database created and migrations run
- [ ] SSL certificate installed
- [ ] SMTP server configured and tested
- [ ] Cloudinary account configured
- [ ] Backup system configured
- [ ] Monitoring tools set up
- [ ] Load testing completed
- [ ] Security audit passed

### Launch Day

- [ ] Deploy application
- [ ] Verify health endpoint
- [ ] Test login flow
- [ ] Test registration flow
- [ ] Verify emails are sent
- [ ] Test file uploads
- [ ] Check security headers
- [ ] Monitor error logs

### Post-Launch

- [ ] Monitor performance metrics
- [ ] Check error rates
- [ ] Review authentication logs
- [ ] Verify backups are running
- [ ] Test disaster recovery plan
- [ ] Document any issues

---

## Support & Maintenance

### Regular Tasks

**Daily**:
- Check application logs for errors
- Monitor failed login attempts
- Verify backup completion

**Weekly**:
- Review security logs
- Check disk space
- Update dependencies (if needed)

**Monthly**:
- Test backup restore procedure
- Review and optimize slow queries
- Security audit
- Dependency updates

### Getting Help

For issues:
1. Check logs with request ID
2. Review `API_DOCUMENTATION.md`
3. Check `IMPLEMENTATION_PROGRESS.md`
4. Review error messages carefully

---

**Last Updated**: 2025-12-13
**Version**: 1.0.0
