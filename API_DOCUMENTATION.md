# Chronos.work API Documentation

Complete API reference for the Chronos.work time tracking system.

---

## Table of Contents

1. [Authentication](#authentication)
2. [Endpoints by Module](#endpoints-by-module)
3. [Authentication Endpoints](#authentication-endpoints)
4. [Time Tracking Endpoints](#time-tracking-endpoints)
5. [Manager Endpoints](#manager-endpoints)
6. [Audit Endpoints](#audit-endpoints)
7. [Error Responses](#error-responses)
8. [Rate Limiting](#rate-limiting)
9. [Security](#security)

---

## Authentication

All protected endpoints require a JWT access token in the Authorization header:

```http
Authorization: Bearer <access_token>
```

### Obtaining Tokens

Use the `/auth/login` endpoint to obtain access and refresh tokens:

```json
{
  "accessToken": "eyJhbGc...",
  "refreshToken": "eyJhbGc...",
  "user": { ... }
}
```

### Token Refresh

When the access token expires, use `/auth/refresh-token` to obtain a new one:

```json
{
  "refreshToken": "eyJhbGc..."
}
```

---

## Endpoints by Module

### Authentication (11 endpoints)
- POST `/auth/register-manager` - Register manager + create company
- POST `/auth/register-employee` - Register employee with invitation
- POST `/auth/login` - User login
- POST `/auth/refresh-token` - Refresh access token
- POST `/auth/logout` - Logout (invalidate refresh token)
- GET `/auth/profile` - Get user profile
- PUT `/auth/profile` - Update user profile
- GET `/auth/profile-photo` - Get profile photo URL
- POST `/auth/upload-photo` - Upload profile photo
- POST `/auth/forgot-password` - Request password reset
- POST `/auth/reset-password` - Reset password with token

### Time Tracking (8 endpoints)
- POST `/timelog/checkin` - Check in with photo + GPS
- POST `/timelog/checkout` - Check out with photo + GPS
- POST `/timelog/manual-checkin` - Retroactive check-in
- POST `/timelog/manual-checkout` - Retroactive check-out
- POST `/timelog/approve` - Approve manual entry (manager)
- POST `/timelog/reject` - Reject manual entry (manager)
- GET `/timelog/pending` - Get pending approvals (manager)
- GET `/timelog` - Get time logs with filters

### Manager (8 endpoints)
- GET `/manager/company` - Get company info
- PUT `/manager/company` - Update company info
- POST `/manager/invitations` - Create invitation
- GET `/manager/invitations` - List invitations (paginated)
- DELETE `/manager/invitations/{id}` - Cancel invitation
- GET `/manager/employees/pending` - Get pending approvals
- GET `/manager/employees` - List employees (paginated)
- POST `/manager/employees/approve` - Approve/reject employee

### Audit (4 endpoints)
- GET `/audit/history` - Get change history (filtered)
- GET `/audit/configuration` - Get audit config
- PUT `/audit/configuration` - Update audit config
- GET `/audit/available-fields` - List trackable fields

---

## Authentication Endpoints

### POST /auth/register-manager

Register a manager and create a company.

**Rate Limit**: 3 requests/hour

**Request Body**:
```json
{
  "company": {
    "name": "My Company",
    "cnpj": "12345678901234",
    "email": "contact@company.com"
  },
  "name": "John Manager",
  "email": "john@company.com",
  "password": "SecurePassword123!",
  "phone": "11999999999"
}
```

**Response** (201 Created):
```json
{
  "message": "Gestor e empresa criados com sucesso",
  "user": { ... },
  "company": { ... },
  "accessToken": "eyJhbGc...",
  "refreshToken": "eyJhbGc..."
}
```

---

### POST /auth/login

Authenticate user with email and password.

**Rate Limit**: 5 requests/minute

**Request Body**:
```json
{
  "email": "user@company.com",
  "password": "SecurePassword123!"
}
```

**Response** (200 OK):
```json
{
  "accessToken": "eyJhbGc...",
  "refreshToken": "eyJhbGc...",
  "user": {
    "id": 1,
    "name": "John Doe",
    "email": "user@company.com",
    "role": "manager",
    "isActive": true,
    "isApproved": true
  }
}
```

**Error Responses**:
- 401 Unauthorized - Invalid credentials
- 403 Forbidden - Account not approved or inactive

---

### GET /auth/profile

Get authenticated user's profile.

**Headers**:
```http
Authorization: Bearer <access_token>
```

**Response** (200 OK):
```json
{
  "id": 1,
  "name": "John Doe",
  "email": "user@company.com",
  "role": "manager",
  "cpf": "12345678901",
  "phone": "11999999999",
  "position": "CTO",
  "department": "Technology",
  "isActive": true,
  "isApproved": true,
  "companyId": 1
}
```

---

## Time Tracking Endpoints

### POST /timelog/checkin

Check in with photo and GPS coordinates.

**Headers**:
```http
Authorization: Bearer <access_token>
Content-Type: multipart/form-data
```

**Form Data**:
- `photo` (file): Check-in photo (required, max 5MB)
- `latitude` (decimal): GPS latitude (required)
- `longitude` (decimal): GPS longitude (required)

**Response** (201 Created):
```json
{
  "message": "Checked in successfully",
  "checkIn": {
    "id": 1,
    "checkIn": "2025-12-13T10:00:00Z",
    "checkInPhoto": "https://cloudinary.com/...",
    "latitude": "-23.550520",
    "longitude": "-46.633308",
    "checkInLocation": "Avenida Paulista, São Paulo, Brasil",
    "userId": 1
  }
}
```

**Error Responses**:
- 400 Bad Request - Invalid coordinates or missing photo
- 400 Bad Request - User already checked in

---

### GET /timelog

Get all time logs for authenticated user.

**Query Parameters**:
- `startDate` (string, optional): Filter from date (YYYY-MM-DD)
- `endDate` (string, optional): Filter to date (YYYY-MM-DD)

**Example**:
```http
GET /timelog?startDate=2025-12-01&endDate=2025-12-31
```

**Response** (200 OK):
```json
[
  {
    "id": 1,
    "checkIn": "2025-12-13T09:00:00Z",
    "checkOut": "2025-12-13T18:00:00Z",
    "checkInPhoto": "https://...",
    "checkOutPhoto": "https://...",
    "checkInLocation": "Office Address",
    "checkOutLocation": "Office Address",
    "isManual": false,
    "status": "approved"
  }
]
```

---

## Manager Endpoints

### POST /manager/invitations

Create employee invitation (manager only).

**Headers**:
```http
Authorization: Bearer <access_token>
```

**Request Body**:
```json
{
  "email": "newemployee@company.com",
  "name": "New Employee",
  "position": "Developer",
  "department": "Technology",
  "expiresAt": "2025-12-20T23:59:59Z"
}
```

**Response** (201 Created):
```json
{
  "message": "Convite criado com sucesso",
  "invitation": {
    "id": 1,
    "code": "A3B7F2C1",
    "email": "newemployee@company.com",
    "name": "New Employee",
    "position": "Developer",
    "expiresAt": "2025-12-20T23:59:59Z",
    "isActive": true,
    "isUsed": false
  }
}
```

---

### GET /manager/employees

List all employees (manager only, paginated).

**Query Parameters**:
- `page` (integer): Page number (default: 1)
- `limit` (integer): Items per page (default: 10, max: 100)
- `status` (string): Filter by status (approved, pending, active, inactive)
- `search` (string): Search by name or email

**Example**:
```http
GET /manager/employees?page=1&limit=20&status=approved&search=john
```

**Response** (200 OK):
```json
{
  "employees": [
    {
      "id": 2,
      "name": "John Employee",
      "email": "john@company.com",
      "role": "employee",
      "position": "Developer",
      "department": "Technology",
      "isActive": true,
      "isApproved": true
    }
  ],
  "pagination": {
    "page": 1,
    "limit": 20,
    "total": 45,
    "pages": 3
  }
}
```

---

## Audit Endpoints

### GET /audit/history

Get user movement history (manager only).

**Query Parameters**:
- `userId` (integer): Filter by user ID
- `fieldName` (string): Filter by field name
- `changedById` (integer): Filter by who made change
- `dateFrom` (string): Filter from date (YYYY-MM-DD)
- `dateTo` (string): Filter to date (YYYY-MM-DD)
- `page` (integer): Page number
- `limit` (integer): Items per page

**Response** (200 OK):
```json
{
  "data": [
    {
      "id": 1,
      "user": {
        "id": 2,
        "name": "John Employee",
        "email": "john@company.com"
      },
      "fieldName": "salary",
      "fieldDisplayName": "Salário",
      "oldValue": "3000",
      "newValue": "3500",
      "diff": "Salário: 3000 → 3500",
      "changedBy": {
        "id": 1,
        "name": "Manager",
        "email": "manager@company.com"
      },
      "justification": "Annual raise",
      "ipAddress": "192.168.1.1",
      "createdAt": "2025-12-13T10:00:00Z"
    }
  ],
  "pagination": {
    "page": 1,
    "limit": 10,
    "total": 25,
    "pages": 3
  }
}
```

---

## Error Responses

All errors follow this format:

```json
{
  "detail": "Error message in Portuguese"
}
```

### HTTP Status Codes

- **200 OK** - Success
- **201 Created** - Resource created
- **400 Bad Request** - Invalid input
- **401 Unauthorized** - Missing or invalid token
- **403 Forbidden** - Insufficient permissions
- **404 Not Found** - Resource not found
- **429 Too Many Requests** - Rate limit exceeded
- **500 Internal Server Error** - Server error

---

## Rate Limiting

Rate limits are enforced per IP address:

| Endpoint | Limit |
|----------|-------|
| Login | 5 requests/minute |
| Registration | 3 requests/hour |
| Password Reset | 3 requests/hour |
| File Upload | 10 requests/minute |
| Default (all others) | 100 requests/minute |

**Rate Limit Headers**:
```http
X-RateLimit-Limit: 5
X-RateLimit-Remaining: 4
X-RateLimit-Reset: 1702468800
```

**429 Response**:
```json
{
  "error": "Rate limit exceeded"
}
```

---

## Security

### Security Headers

All responses include security headers:

- `X-Frame-Options: DENY`
- `X-Content-Type-Options: nosniff`
- `X-XSS-Protection: 1; mode=block`
- `Content-Security-Policy: default-src 'none'`
- `X-Request-ID: <uuid>`

### Request Tracking

Every request/response includes a unique request ID:

```http
X-Request-ID: 550e8400-e29b-41d4-a716-446655440000
```

Use this ID for debugging and support requests.

### Authentication Audit

All authentication attempts are logged:
- Login attempts (success/failure)
- Registration attempts
- Password reset requests
- Logout events

Logs include: IP address, user agent, request ID, failure reason.

---

## Interactive Documentation

Access interactive API documentation at:

**Scalar UI**: http://localhost:8000/docs

Features:
- Test endpoints directly
- View request/response schemas
- Authentication support
- Code examples

---

## Support

For issues or questions:
- Check `IMPLEMENTATION_PROGRESS.md` for known issues
- Review `README.md` for setup help
- Check logs with request ID for debugging

---

**Total Endpoints**: 31
**Last Updated**: 2025-12-13
**API Version**: 1.0.0
