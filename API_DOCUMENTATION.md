# VeriLex AI Backend API Documentation

Complete API reference for VeriLex AI backend with all endpoints, request/response formats, and examples.

## Base URL

```
http://localhost:8000/api
```

## Authentication

All endpoints (except `/auth/signup` and `/auth/login`) require JWT authentication via Bearer token:

```
Authorization: Bearer <access_token>
```

## Response Format

All responses follow a consistent format:

**Success Response:**
```json
{
  "success": true,
  "message": "Operation successful",
  "data": {}
}
```

**Error Response:**
```json
{
  "success": false,
  "error_code": "ERROR_CODE",
  "message": "Error message",
  "details": {},
  "timestamp": "2024-01-15T10:30:00Z"
}
```

---

## Authentication Endpoints

### POST /auth/signup
Register a new user.

**Request:**
```json
{
  "email": "user@example.com",
  "username": "username",
  "password": "securepassword",
  "full_name": "John Doe",
  "company": "Acme Corp"
}
```

**Response:**
```json
{
  "success": true,
  "message": "User registered successfully",
  "data": {
    "access_token": "eyJhbGc...",
    "refresh_token": "eyJhbGc...",
    "token_type": "bearer",
    "user": {
      "id": "uuid",
      "email": "user@example.com",
      "username": "username",
      "full_name": "John Doe"
    }
  }
}
```

### POST /auth/login
Authenticate user and get tokens.

**Request:**
```json
{
  "email": "user@example.com",
  "password": "securepassword"
}
```

**Response:**
```json
{
  "success": true,
  "message": "Login successful",
  "data": {
    "access_token": "eyJhbGc...",
    "refresh_token": "eyJhbGc...",
    "token_type": "bearer",
    "user": {
      "id": "uuid",
      "email": "user@example.com"
    }
  }
}
```

### POST /auth/refresh
Refresh access token.

**Request:**
```json
{
  "refresh_token": "eyJhbGc..."
}
```

**Response:**
```json
{
  "success": true,
  "message": "Token refreshed successfully",
  "data": {
    "access_token": "eyJhbGc...",
    "refresh_token": "eyJhbGc...",
    "token_type": "bearer",
    "expires_in": 1800
  }
}
```

### POST /auth/verify-email
Verify user email address.

**Request:**
```json
{
  "token": "verification_token"
}
```

### POST /auth/change-password
Change user password.

**Request:**
```json
{
  "current_password": "oldpassword",
  "new_password": "newpassword"
}
```

### GET /auth/me
Get current user information.

**Response:**
```json
{
  "success": true,
  "message": "User information retrieved",
  "data": {
    "id": "uuid",
    "email": "user@example.com",
    "username": "username",
    "full_name": "John Doe",
    "company": "Acme Corp",
    "role": "user",
    "is_verified": true,
    "is_active": true
  }
}
```

---

## User Endpoints

### GET /users/profile
Get current user profile.

### PUT /users/profile
Update current user profile.

**Request:**
```json
{
  "full_name": "Jane Doe",
  "company": "New Company"
}
```

### GET /users/{user_id}
Get user by ID (admin or self only).

### DELETE /users/profile
Deactivate user account.

### GET /users/stats/overview
Get user statistics.

**Response:**
```json
{
  "success": true,
  "data": {
    "user_id": "uuid",
    "documents_count": 5,
    "contracts_count": 3,
    "reports_count": 8
  }
}
```

---

## Contract Endpoints

### POST /contracts/analyze
Analyze a contract document.

**Request:**
```json
{
  "document_id": "doc-uuid",
  "contract_type": "employment_contract"
}
```

**Response:**
```json
{
  "success": true,
  "message": "Contract analyzed successfully",
  "data": {
    "id": "contract-uuid",
    "status": "completed",
    "contract_type": "employment_contract",
    "title": "Employment Agreement",
    "summary": "Full-time employment contract...",
    "hidden_clauses": ["Non-compete clause", "Arbitration clause"],
    "missing_clauses": ["Severance terms", "Benefits details"],
    "risk_score": 65.5,
    "risk_level": "medium",
    "suggestions": ["Review non-compete clause", "Clarify benefits"],
    "analysis_time_ms": 2450
  }
}
```

### GET /contracts/{contract_id}
Get contract by ID.

### GET /contracts
List user's contracts (paginated).

**Query Parameters:**
- `skip` (int, default: 0) - Skip count
- `limit` (int, default: 20) - Limit count

### GET /contracts/high-risk
Get high-risk contracts for user.

### DELETE /contracts/{contract_id}
Delete contract.

---

## Document Endpoints

### POST /documents/upload
Upload a document.

**Query Parameters:**
- `filename` (string, required) - File name
- `file_type` (string, default: "pdf") - File type
- `document_type` (string) - Document type

**Response:**
```json
{
  "success": true,
  "message": "Document uploaded successfully",
  "data": {
    "id": "doc-uuid",
    "filename": "contract.pdf",
    "file_size": 102400,
    "file_type": "pdf",
    "upload_status": "success"
  }
}
```

### GET /documents/{document_id}
Get document by ID.

### GET /documents
List user's documents (paginated).

### GET /documents/recent
Get recent documents.

**Query Parameters:**
- `limit` (int, default: 10) - Limit count

### DELETE /documents/{document_id}
Delete document.

---

## Scam Detection Endpoints

### POST /scams/detect
Detect scam in a document.

**Request:**
```json
{
  "document_id": "doc-uuid"
}
```

**Response:**
```json
{
  "success": true,
  "message": "Scam detection completed",
  "data": {
    "id": "report-uuid",
    "status": "completed",
    "scam_probability": 78.5,
    "risk_level": "high",
    "phishing_indicators": ["Urgent action required", "Verify account"],
    "suspicious_urls": ["bit.ly/xyz123", "short.link/abc"],
    "language_patterns": ["Urgency language detected", "Authority impersonation"],
    "recommendations": "HIGH RISK: This appears to be a scam. Do not engage.",
    "analysis_time_ms": 1850
  }
}
```

### GET /scams/{report_id}
Get scam detection report.

### GET /scams
List scam detection reports (paginated).

### DELETE /scams/{report_id}
Delete scam report.

---

## Business Verification Endpoints

### POST /business/verify
Verify a business.

**Request:**
```json
{
  "business_name": "Acme Corporation",
  "website_url": "https://acme.com"
}
```

**Response:**
```json
{
  "success": true,
  "message": "Business verification completed",
  "data": {
    "id": "business-uuid",
    "business_name": "Acme Corporation",
    "website_url": "https://acme.com",
    "trust_score": 85.0,
    "risk_level": "low",
    "verification_status": "verified",
    "domain_info": {
      "registered": true,
      "registrar": "GoDaddy",
      "registration_date": "2020-01-15"
    },
    "ssl_info": {
      "valid": true,
      "issuer": "Let's Encrypt",
      "expiry_date": "2025-01-15"
    },
    "business_presence": {
      "linkedin": true,
      "crunchbase": true,
      "google_business": true
    }
  }
}
```

### GET /business/{business_id}
Get business verification result.

### GET /business
List verified businesses (paginated).

### GET /business/suspicious
Get suspicious businesses.

### GET /business/verified
Get verified businesses.

### DELETE /business/{business_id}
Delete business verification record.

---

## Report Endpoints

### GET /reports/{report_id}
Get report by ID.

### GET /reports
List reports (paginated, optional type filter).

**Query Parameters:**
- `report_type` (string) - Filter by type (contract, scam, business, document, legal)
- `skip` (int, default: 0) - Skip count
- `limit` (int, default: 20) - Limit count

### GET /reports/recent
Get recent reports.

### POST /reports/{report_id}/export
Export report in specified format.

**Query Parameters:**
- `export_format` (string, default: "json") - Format (json, pdf, docx)

### GET /reports/stats/overview
Get report statistics.

**Response:**
```json
{
  "success": true,
  "data": {
    "total_reports": 15,
    "by_type": {
      "contract": 5,
      "scam": 4,
      "business": 6
    },
    "by_status": {
      "completed": 14,
      "pending": 1
    },
    "average_risk_score": 62.3,
    "high_risk_count": 4,
    "medium_risk_count": 7,
    "low_risk_count": 4
  }
}
```

### DELETE /reports/{report_id}
Delete report.

---

## Legal Assistant Endpoints

### POST /legal/session
Create a new legal chat session.

**Request:**
```json
{
  "topic": "employment_law"
}
```

### POST /legal/{chat_id}/message
Add message to chat session.

**Request:**
```json
{
  "message": "What are my rights as an employee?"
}
```

### GET /legal/{chat_id}
Get chat session by ID.

### GET /legal
List chat sessions (paginated).

### GET /legal/recent
Get recent chat sessions.

### POST /legal/ask
Ask a legal question.

**Request:**
```json
{
  "question": "What should I know about non-compete clauses?"
}
```

**Response:**
```json
{
  "success": true,
  "data": {
    "question": "What should I know about non-compete clauses?",
    "response": "Legal guidance provided...",
    "confidence": 0.85,
    "sources": [],
    "disclaimer": "This is not legal advice. Always consult with a qualified attorney."
  }
}
```

### DELETE /legal/{chat_id}
Delete chat session.

---

## Settings Endpoints

### GET /settings
Get user settings.

**Response:**
```json
{
  "success": true,
  "data": {
    "user_id": "uuid",
    "email": "user@example.com",
    "preferences": {
      "notifications_enabled": true,
      "email_alerts": true,
      "high_risk_alerts": true,
      "weekly_summary": true,
      "theme": "light",
      "language": "en"
    },
    "privacy": {
      "profile_public": false,
      "share_analytics": true,
      "data_retention_days": 90
    },
    "security": {
      "two_factor_enabled": false,
      "login_notifications": true,
      "ip_whitelist_enabled": false
    }
  }
}
```

### PUT /settings
Update user settings.

### GET /settings/notifications
Get notification settings.

### PUT /settings/notifications
Update notification settings.

### GET /settings/privacy
Get privacy settings.

### PUT /settings/privacy
Update privacy settings.

### GET /settings/security
Get security settings.

### PUT /settings/security
Update security settings.

---

## Error Codes

| Code | Status | Description |
|------|--------|-------------|
| INVALID_CREDENTIALS | 401 | Invalid email or password |
| USER_NOT_FOUND | 404 | User not found |
| USER_ALREADY_EXISTS | 409 | Email or username already registered |
| INVALID_TOKEN | 401 | Invalid or expired token |
| DOCUMENT_NOT_FOUND | 404 | Document not found |
| CONTRACT_NOT_FOUND | 404 | Contract not found |
| UNAUTHORIZED | 401 | Unauthorized access |
| FORBIDDEN | 403 | Forbidden access |
| INTERNAL_SERVER_ERROR | 500 | Server error |

---

## Rate Limiting

Rate limiting is implemented per user:
- 100 requests per minute for regular endpoints
- 10 requests per minute for analysis endpoints
- 5 requests per minute for export endpoints

---

## Pagination

Paginated endpoints return:

```json
{
  "success": true,
  "data": {
    "total": 100,
    "page": 1,
    "page_size": 20,
    "total_pages": 5,
    "items": []
  }
}
```

---

## Examples

### Complete Workflow Example

1. **Register User:**
```bash
curl -X POST http://localhost:8000/api/auth/signup \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "username": "user123",
    "password": "SecurePass123!",
    "full_name": "John Doe",
    "company": "Acme Corp"
  }'
```

2. **Upload Document:**
```bash
curl -X POST "http://localhost:8000/api/documents/upload?filename=contract.pdf&file_type=pdf&document_type=contract" \
  -H "Authorization: Bearer <access_token>"
```

3. **Analyze Contract:**
```bash
curl -X POST http://localhost:8000/api/contracts/analyze \
  -H "Authorization: Bearer <access_token>" \
  -H "Content-Type: application/json" \
  -d '{
    "document_id": "doc-uuid",
    "contract_type": "employment_contract"
  }'
```

4. **Get Report:**
```bash
curl -X GET http://localhost:8000/api/reports/report-uuid \
  -H "Authorization: Bearer <access_token>"
```

---

## Webhooks (Coming Soon)

Webhooks for real-time notifications:
- `analysis.completed` - When analysis completes
- `high_risk_detected` - When high-risk content detected
- `report.generated` - When report is generated

---

## Support

For API support and questions, contact: api-support@verilex.ai
