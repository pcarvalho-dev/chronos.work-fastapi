# Production Deployment Checklist

Complete checklist for deploying Chronos.work FastAPI to production environments.

**Last Updated**: 2025-12-13

---

## 📋 Pre-Deployment Checklist

### 1. Environment Configuration

#### Required Environment Variables
- [ ] All environment variables configured in `.env.production`
- [ ] `ENVIRONMENT=production` set
- [ ] `DEBUG=False` set
- [ ] Strong JWT secrets generated (`openssl rand -hex 32`)
- [ ] `JWT_ACCESS_SECRET` changed from default (min 32 characters)
- [ ] `JWT_REFRESH_SECRET` changed from default (min 32 characters)
- [ ] Database URL configured for production database
- [ ] SMTP credentials configured and tested
- [ ] Cloudinary credentials configured and tested
- [ ] Frontend URL set to production domain
- [ ] CORS origins restricted to production domains only (no wildcards)

#### Security Configuration
- [ ] `.env` file excluded from version control (in `.gitignore`)
- [ ] No secrets committed to Git repository
- [ ] Environment variables stored securely (vault, secrets manager)
- [ ] Separate `.env.production` file for production
- [ ] Database password is strong and unique
- [ ] SMTP password uses app-specific password (not main password)

### 2. Database Setup

#### PostgreSQL Configuration
- [ ] PostgreSQL 16+ installed and running
- [ ] Production database created
- [ ] Database user created with appropriate permissions
- [ ] Connection pooling configured (PgBouncer recommended)
- [ ] Database backups configured (automated daily)
- [ ] Backup restoration tested
- [ ] All migrations applied (`alembic upgrade head`)
- [ ] Migration history verified (`alembic current`)
- [ ] Database indexes verified (check `pg_indexes`)

#### Performance Optimization
- [ ] PostgreSQL configuration optimized (see `postgres.conf`)
- [ ] Shared buffers set appropriately (25% of RAM)
- [ ] Effective cache size configured (75% of RAM)
- [ ] Connection limits set based on expected load
- [ ] Autovacuum enabled and tuned
- [ ] Slow query logging enabled

### 3. Application Security

#### Authentication & Authorization
- [ ] JWT token expiration times appropriate for use case
- [ ] Password hashing verified (bcrypt with proper rounds)
- [ ] Rate limiting enabled and tested
- [ ] Rate limits appropriate for production traffic:
  - [ ] Login: 5 requests/minute
  - [ ] Registration: 3 requests/hour
  - [ ] Password reset: 3 requests/hour
  - [ ] File upload: 10 requests/minute
  - [ ] Default API: 100 requests/minute
- [ ] Multi-tenant isolation tested (see `tests/test_multi_tenant.py`)

#### Security Headers
- [ ] Security headers middleware enabled
- [ ] X-Frame-Options: DENY configured
- [ ] X-Content-Type-Options: nosniff configured
- [ ] Content-Security-Policy configured
- [ ] HSTS header enabled (after HTTPS setup)
- [ ] Headers verified at https://securityheaders.com

#### SSL/TLS Configuration
- [ ] SSL certificate obtained (Let's Encrypt, commercial CA)
- [ ] Certificate installed and configured
- [ ] HTTPS enabled on all endpoints
- [ ] HTTP to HTTPS redirect configured
- [ ] SSL/TLS version configured (TLS 1.2+, disable TLS 1.0/1.1)
- [ ] Strong cipher suites configured
- [ ] Certificate auto-renewal configured

#### Input Validation
- [ ] All inputs validated with Pydantic schemas
- [ ] File upload size limits enforced (5MB for photos)
- [ ] File type validation enabled
- [ ] SQL injection prevention verified (parameterized queries)
- [ ] XSS prevention verified (automatic in FastAPI)

### 4. Application Testing

#### Functional Testing
- [ ] All 31 endpoints tested manually or via integration tests
- [ ] Manager registration flow tested
- [ ] Employee registration with invitation tested
- [ ] Login/logout flow tested
- [ ] Token refresh tested
- [ ] Password reset flow tested
- [ ] Profile photo upload tested
- [ ] Time tracking (check-in/check-out) tested
- [ ] Manual time entry approval workflow tested
- [ ] Employee management tested
- [ ] Audit system tested
- [ ] Email delivery tested (all 6 templates)

#### Automated Testing
- [ ] All unit tests passing (`pytest tests/test_security.py`)
- [ ] All integration tests passing (`pytest tests/test_auth_endpoints.py`)
- [ ] Multi-tenant isolation tests passing (`pytest tests/test_multi_tenant.py`)
- [ ] JWT service tests passing (`pytest tests/test_jwt_service.py`)
- [ ] Test coverage > 80% (`pytest --cov=app`)

#### Security Testing
- [ ] Security audit completed (`bandit -r app/`)
- [ ] No high or medium severity issues from Bandit
- [ ] Dependency vulnerabilities checked (`poetry audit` or similar)
- [ ] Rate limiting tested and confirmed working
- [ ] Authentication bypass attempts tested
- [ ] SQL injection attempts tested
- [ ] File upload attacks tested (large files, wrong types)

#### Load Testing
- [ ] Load testing performed (recommended: Locust, K6, or Apache Bench)
- [ ] Performance acceptable under expected load
- [ ] Response times within SLA (< 200ms for most endpoints)
- [ ] Database connection pool sized appropriately
- [ ] Memory usage stable under load
- [ ] No memory leaks detected

### 5. Infrastructure Setup

#### Server/Container Configuration
- [ ] Server/container properly sized (CPU, RAM, disk)
- [ ] Docker installed and configured (if using Docker)
- [ ] Docker Compose version 3.8+ installed
- [ ] Container resource limits configured (see `docker-compose.prod.yml`)
- [ ] Health checks configured for all containers
- [ ] Auto-restart policies configured
- [ ] Log rotation configured

#### Networking
- [ ] Firewall configured (allow 80, 443, deny others)
- [ ] Port 5432 (PostgreSQL) not exposed to public
- [ ] Reverse proxy configured (Nginx, Caddy, Traefik)
- [ ] CDN configured for static assets (optional)
- [ ] DDoS protection configured (Cloudflare, AWS Shield)

#### Monitoring & Logging
- [ ] Application logging configured
- [ ] Log aggregation setup (ELK, Loki, CloudWatch)
- [ ] Error tracking configured (Sentry, Rollbar, Bugsnag)
- [ ] Performance monitoring setup (New Relic, DataDog, Prometheus)
- [ ] Uptime monitoring configured (UptimeRobot, Pingdom)
- [ ] Alerts configured for:
  - [ ] Application errors (500 errors)
  - [ ] High response times (> 1s)
  - [ ] Failed health checks
  - [ ] High CPU/memory usage
  - [ ] Disk space low
  - [ ] Database connection failures
  - [ ] Failed login attempts (brute force detection)

### 6. Backup & Recovery

#### Backup Configuration
- [ ] Database backups automated (daily minimum)
- [ ] Backup retention policy defined (30 days recommended)
- [ ] Backups stored in separate location
- [ ] Backup encryption enabled
- [ ] `.env` file backed up securely (encrypted)
- [ ] Cloudinary account credentials backed up

#### Disaster Recovery
- [ ] Backup restoration tested successfully
- [ ] Recovery time objective (RTO) defined
- [ ] Recovery point objective (RPO) defined
- [ ] Disaster recovery plan documented
- [ ] Failover procedure documented
- [ ] Team trained on recovery procedures

### 7. Email Configuration

#### SMTP Setup
- [ ] SMTP server configured and accessible
- [ ] SMTP credentials valid and tested
- [ ] From address configured correctly
- [ ] SPF record configured for domain
- [ ] DKIM configured for domain
- [ ] DMARC policy configured
- [ ] Email delivery tested to multiple providers (Gmail, Outlook, etc.)
- [ ] Email rate limits understood and configured
- [ ] Bounce handling configured

#### Email Templates
- [ ] All 6 email templates tested:
  - [ ] Welcome email (manager registration)
  - [ ] Welcome email (employee registration)
  - [ ] Invitation email
  - [ ] Approval email
  - [ ] Rejection email
  - [ ] Password reset email
- [ ] Email rendering tested (desktop, mobile)
- [ ] Links in emails verified

### 8. Third-Party Services

#### Cloudinary
- [ ] Cloudinary account in good standing
- [ ] API limits understood
- [ ] Folder structure configured
- [ ] Image optimization settings configured
- [ ] Backup strategy for uploaded photos

#### External APIs
- [ ] Nominatim API (geocoding) tested
- [ ] Rate limits understood
- [ ] Fallback strategy for API failures
- [ ] API timeouts configured

---

## 🚀 Deployment Checklist

### 1. Pre-Deployment

#### Code Preparation
- [ ] All changes committed to Git
- [ ] Version tagged in Git (e.g., `v1.0.0`)
- [ ] Changelog updated
- [ ] Release notes prepared

#### Final Verification
- [ ] All tests passing in CI/CD
- [ ] Code review completed
- [ ] Security review completed
- [ ] Performance benchmarks met
- [ ] Documentation up to date

### 2. Deployment Execution

#### Initial Deployment
- [ ] Production environment file configured (`.env.production`)
- [ ] Database migrations applied (`alembic upgrade head`)
- [ ] Application deployed (Docker, cloud platform, or manual)
- [ ] Health check endpoint responding (`/health`)
- [ ] Reverse proxy configured and running
- [ ] SSL certificate active and valid

#### Smoke Testing
- [ ] Application accessible via production URL
- [ ] HTTPS working correctly
- [ ] Health check returning 200 OK
- [ ] API documentation accessible (`/docs`)
- [ ] Login working
- [ ] Registration working
- [ ] Email sending working
- [ ] Photo upload working
- [ ] Database queries working

### 3. Post-Deployment

#### Verification
- [ ] All critical endpoints tested in production
- [ ] Monitoring dashboards showing healthy metrics
- [ ] No errors in application logs
- [ ] Database connections stable
- [ ] Email delivery confirmed
- [ ] Security headers verified
- [ ] Rate limiting working

#### Monitoring Setup
- [ ] First 24 hours monitoring scheduled
- [ ] On-call rotation configured
- [ ] Alert channels confirmed (Slack, PagerDuty, email)
- [ ] Runbook prepared for common issues

---

## 📊 Production Monitoring

### Daily Checks
- [ ] Review error logs for unusual activity
- [ ] Check failed login attempts in `auth_log` table
- [ ] Verify backup completion
- [ ] Monitor disk space usage
- [ ] Check application performance metrics

### Weekly Checks
- [ ] Review slow query logs
- [ ] Check security audit logs (`user_movement_history`)
- [ ] Verify SSL certificate expiration date
- [ ] Review rate limit violations
- [ ] Update dependencies if needed (`poetry update`)

### Monthly Checks
- [ ] Test backup restoration procedure
- [ ] Review and optimize slow queries
- [ ] Security vulnerability scan
- [ ] Dependency updates and security patches
- [ ] Review and update documentation
- [ ] Review capacity and scaling needs

---

## 🔧 Rollback Plan

### Preparation
- [ ] Previous version tagged in Git
- [ ] Database backup before deployment
- [ ] Rollback procedure documented
- [ ] Team aware of rollback procedure

### Rollback Steps
1. [ ] Stop current application version
2. [ ] Restore database backup (if migrations changed)
3. [ ] Deploy previous application version
4. [ ] Verify health check
5. [ ] Test critical functionality
6. [ ] Notify stakeholders
7. [ ] Document rollback reason
8. [ ] Plan fix and re-deployment

---

## 📈 Performance Benchmarks

### Expected Performance Metrics
- **API Response Times**:
  - [ ] Health check: < 50ms
  - [ ] Authentication endpoints: < 200ms
  - [ ] Time tracking endpoints: < 300ms (includes photo upload)
  - [ ] Manager endpoints: < 150ms
  - [ ] Audit endpoints: < 200ms

- **Database Performance**:
  - [ ] Query execution time: < 50ms (95th percentile)
  - [ ] Connection pool utilization: < 70%
  - [ ] No connection timeouts

- **Resource Usage**:
  - [ ] Application memory: < 1GB per worker
  - [ ] CPU usage: < 60% average
  - [ ] Database memory: < 80% of allocated
  - [ ] Disk I/O: < 70% capacity

---

## 🔐 Security Monitoring

### Authentication Monitoring
- [ ] Monitor `auth_log` table for:
  - [ ] Failed login attempts (> 5 from same IP in 1 hour)
  - [ ] Successful logins from unusual locations
  - [ ] Multiple failed password resets
  - [ ] Registration attempts from blacklisted emails

### Audit Logging
- [ ] Review `user_movement_history` for:
  - [ ] Unauthorized sensitive field changes
  - [ ] Bulk user updates
  - [ ] Changes without justification (when required)
  - [ ] Changes from unexpected IPs

---

## 📚 Documentation Requirements

### User Documentation
- [ ] API documentation complete and accurate (`API_DOCUMENTATION.md`)
- [ ] Getting started guide available
- [ ] Troubleshooting guide available

### Technical Documentation
- [ ] Architecture documentation current
- [ ] Deployment guide complete (`DEPLOYMENT_GUIDE.md`)
- [ ] Runbook for common issues
- [ ] Disaster recovery procedures documented

### Operational Documentation
- [ ] On-call procedures documented
- [ ] Escalation procedures defined
- [ ] Contact information current
- [ ] SLA/SLO defined and documented

---

## ✅ Final Sign-Off

Before going live, confirm:

- [ ] All items in Pre-Deployment Checklist completed
- [ ] All items in Deployment Checklist completed
- [ ] Team trained on monitoring and support procedures
- [ ] Stakeholders notified of deployment schedule
- [ ] Rollback plan tested and ready
- [ ] Support team prepared for go-live
- [ ] Communication plan for issues ready

**Deployed By**: ________________
**Date**: ________________
**Version**: ________________
**Sign-Off**: ________________

---

## 🆘 Emergency Contacts

- **On-Call Engineer**: ________________
- **DevOps Lead**: ________________
- **Database Administrator**: ________________
- **Security Team**: ________________
- **Management**: ________________

---

## 📞 Support Information

- **Status Page**: ________________
- **Monitoring Dashboard**: ________________
- **Log Aggregation**: ________________
- **Issue Tracking**: ________________
- **Documentation**: See README.md, API_DOCUMENTATION.md, DEPLOYMENT_GUIDE.md

---

**Last Updated**: 2025-12-13
**Version**: 1.0.0
**Maintained By**: DevOps Team
