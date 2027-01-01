# VeriLex AI 

Production-grade backend for VeriLex AI - Trust & Legal Intelligence Platform. Built with FastAPI, SQLAlchemy,Langchain LangGraph, and PostgreSQL.

## Overview

VeriLex AI backend provides a sophisticated multi-agent system for analyzing contracts, detecting scams, verifying businesses, and providing legal guidance. The system uses LangGraph for agent orchestration and LangChain for LLM integration.

## Features

**Core Capabilities:**
- User authentication with JWT tokens
- Multi-agent analysis system with 7 specialized agents
- Contract intelligence and risk analysis
- Scam detection and phishing identification
- Business verification and trust scoring
- Document intelligence and entity extraction
- Legal research and guidance
- Risk aggregation and reporting
- Deterministic quick checks (URL safety, scam-message checks, clause checks, business trust scoring, entity extraction) with evidence, no LLM call required
- Instant frontend panels for the quick checks (scam message, URL safety, entity extraction) with evidence highlighted in place

**Technical Features:**
- Async/await throughout for high performance
- Clean Architecture with separation of concerns
- Repository Pattern for data access
- Service Layer for business logic
- Comprehensive error handling
- Structured logging
- Type safety with Pydantic v2
- Database migrations ready

## Architecture

### Project Structure

```
verilex-backend/
├── api/                    # API routes and dependencies
│   ├── routes/            # Endpoint implementations
│   │   ├── auth.py        # Authentication endpoints
│   │   ├── users.py       # User management endpoints
│   │   ├── contracts.py   # Contract analysis endpoints
│   │   └── documents.py   # Document management endpoints
│   ├── dependencies.py    # Dependency injection
│   └── __init__.py
├── agents/                # LangGraph agents
│   ├── state.py          # Agent state management
│   ├── supervisor.py     # Supervisor agent
│   ├── contract_agent.py # Contract analysis agent
│   ├── scam_agent.py     # Scam detection agent
│   ├── business_agent.py # Business verification agent
│   ├── document_agent.py # Document intelligence agent
│   ├── legal_agent.py    # Legal research agent
│   ├── risk_agent.py     # Risk assessment agent
│   └── __init__.py
├── graphs/               # LangGraph workflows
│   ├── analysis_graph.py # Multi-agent orchestration
│   └── __init__.py
├── services/             # Business logic
│   ├── auth_service.py   # Authentication service
│   ├── user_service.py   # User management service
│   ├── contract_service.py # Contract analysis service
│   ├── document_service.py # Document management service
│   ├── url_safety.py      # Heuristic URL safety checker
│   ├── clause_checks.py   # Heuristic contract clause checks
│   ├── business_trust.py  # Explainable business trust scoring
│   ├── document_entities.py # Deterministic entity extraction
│   ├── message_scam.py    # Heuristic scam-message checker
│   ├── quick_checks.py    # Validation layer for quick-check API
│   └── __init__.py
├── tests/                 # Pytest suite (incl. deterministic-check tests)
├── repositories/         # Data access layer
│   ├── base.py          # Base repository with CRUD
│   ├── user_repository.py
│   ├── document_repository.py
│   ├── contract_repository.py
│   ├── report_repository.py
│   ├── business_repository.py
│   ├── chat_repository.py
│   └── __init__.py
├── models/              # SQLAlchemy ORM models
│   ├── user.py
│   ├── document.py
│   ├── contract.py
│   ├── report.py
│   ├── business.py
│   ├── risk_history.py
│   ├── chat.py
│   └── __init__.py
├── schemas/             # Pydantic validation schemas
│   ├── user.py
│   ├── auth.py
│   ├── document.py
│   ├── contract.py
│   ├── report.py
│   ├── business.py
│   ├── chat.py
│   ├── responses.py
│   └── __init__.py
├── core/               # Core utilities
│   ├── config.py      # Configuration management
│   ├── security.py    # JWT and password utilities
│   ├── exceptions.py  # Custom exceptions
│   ├── constants.py   # Enums and constants
│   └── __init__.py
├── db/                # Database
│   ├── database.py    # Database connection and manager
│   └── __init__.py
├── main.py           # FastAPI application entry point
├── requirements.txt  # Python dependencies
├── .env.example      # Environment variables template
└── README.md         # This file
```

### Multi-Agent System

The system uses LangGraph to orchestrate 7 specialized agents:

1. **Supervisor Agent** - Intent detection and task routing
2. **Contract Intelligence Agent** - Contract analysis and risk scoring
3. **Scam Detection Agent** - Phishing and fraud detection
4. **Business Verification Agent** - Business legitimacy verification
5. **Document Intelligence Agent** - Information extraction
6. **Legal Research Agent** - Legal concept identification
7. **Risk Assessment Agent** - Risk aggregation and scoring

## Installation

### Prerequisites

- Python 3.11+
- PostgreSQL 14+
- Redis 7+

### Setup

1. **Clone and navigate to backend directory:**
   ```bash
   cd verilex-backend
   ```

2. **Create virtual environment:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment:**
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

5. **Initialize database:**
   ```bash
   # Alembic migrations (when available)
   # alembic upgrade head
   ```

6. **Run development server:**
   ```bash
   python main.py
   ```

The API will be available at `http://localhost:8000`

## Configuration

Environment variables in `.env`:

**Application:**
- `APP_NAME` - Application name
- `APP_VERSION` - Application version
- `DEBUG` - Debug mode
- `ENVIRONMENT` - Environment (development, staging, production)

**Server:**
- `HOST` - Server host (default: 0.0.0.0)
- `PORT` - Server port (default: 8000)
- `WORKERS` - Number of workers
- `RELOAD` - Auto-reload on file changes

**Database:**
- `DATABASE_URL` - PostgreSQL connection string
- `DATABASE_ECHO` - Log SQL queries
- `DATABASE_POOL_SIZE` - Connection pool size

**Redis:**
- `REDIS_URL` - Redis connection string
- `REDIS_CACHE_TTL` - Cache TTL in seconds

**JWT:**
- `SECRET_KEY` - JWT secret key
- `ALGORITHM` - JWT algorithm (HS256)
- `ACCESS_TOKEN_EXPIRE_MINUTES` - Access token expiry
- `REFRESH_TOKEN_EXPIRE_DAYS` - Refresh token expiry

**LLM:**
- `OPENAI_API_KEY` - OpenAI API key
- `OPENAI_MODEL` - OpenAI model
- `LLM_PROVIDER` - LLM provider (openai, google, etc.)
- `LLM_TEMPERATURE` - Model temperature
- `LLM_MAX_TOKENS` - Max tokens per response

## API Endpoints

### Authentication

- `POST /api/auth/signup` - Register new user
- `POST /api/auth/login` - Login user
- `POST /api/auth/refresh` - Refresh access token
- `POST /api/auth/verify-email` - Verify email
- `POST /api/auth/change-password` - Change password
- `POST /api/auth/logout` - Logout user
- `GET /api/auth/me` - Get current user

### Users

- `GET /api/users/profile` - Get user profile
- `PUT /api/users/profile` - Update user profile
- `GET /api/users/{user_id}` - Get user by ID
- `DELETE /api/users/profile` - Deactivate account
- `GET /api/users/stats/overview` - Get user statistics

### Contracts

- `POST /api/contracts/analyze` - Analyze contract
- `GET /api/contracts/{contract_id}` - Get contract
- `GET /api/contracts` - List contracts
- `GET /api/contracts/high-risk` - Get high-risk contracts
- `DELETE /api/contracts/{contract_id}` - Delete contract

### Documents

- `POST /api/documents/upload` - Upload document
- `GET /api/documents/{document_id}` - Get document
- `GET /api/documents` - List documents
- `GET /api/documents/recent` - Get recent documents
- `DELETE /api/documents/{document_id}` - Delete document

### Quick Checks (deterministic, authenticated)

Instant checks backed by `services/quick_checks.py`: no LLM call, no
database write and no monthly-quota spend, unlike the full scam/contract
analyses. Authentication is required so the endpoints cannot be used as a
free public oracle.

- `POST /api/quick-checks/url` - Heuristic URL safety verdict with evidence reasons (`{"url": "..."}`, max 2048 chars)
- `POST /api/quick-checks/message` - Heuristic scam-message verdict with evidence spans per finding (`{"text": "..."}`, max 20,000 chars)
- `POST /api/quick-checks/entities` - Extract emails, dates, amounts and more, with evidence spans (`{"text": "..."}`, max 20,000 chars)

All three return the standard `SuccessResponse` envelope; invalid input
returns `422` with the validation message.

### Instant frontend panels

The dashboard surfaces the same endpoints as paste-and-check panels, so a
suspicious message, link or document excerpt can be checked without starting
a full analysis. Findings come back with character spans, and the evidence is
highlighted in place in the original text:

| Panel | Where | Endpoint |
| --- | --- | --- |
| `QuickMessageCheck.tsx` | Scam Detection page | `POST /api/quick-checks/message` |
| `QuickUrlCheck.tsx` | Scam Detection page | `POST /api/quick-checks/url` |
| `QuickEntityExtract.tsx` | Document Intelligence page | `POST /api/quick-checks/entities` |

The panels share the typed client in
`verilex-frontend/client/src/lib/quickChecks.ts`, which also carries the
evidence-highlighting helpers.

## Deterministic Checks

Alongside the LangGraph agents, `verilex-backend/services/` contains small,
dependency-free heuristic modules. Each returns a verdict/score plus the
evidence behind it, so results are explainable and unit-testable without an
LLM or database:

| Module | Entry point | What it does |
| --- | --- | --- |
| `url_safety.py` | URL safety checker | Flags risky URL patterns with evidence reasons |
| `clause_checks.py` | `check_clauses(text)` | Finds risky/missing contract clauses with excerpts |
| `business_trust.py` | `score_business_trust(...)` | Explainable trust score from weighted signals |
| `document_entities.py` | `extract_entities(text)` | Emails, dates, amounts etc. with evidence spans |
| `message_scam.py` | `assess_message(text)` | Scam-message heuristics with evidence spans per finding |
| `quick_checks.py` | `check_url(url)`, `check_message(text)`, `extract_document_entities(text)` | Input validation + JSON-ready results for the quick-check API |

## Usage Examples

### User Signup

```bash
curl -X POST http://localhost:8000/api/auth/signup \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "username": "username",
    "password": "securepassword",
    "full_name": "John Doe",
    "company": "Acme Corp"
  }'
```

### Contract Analysis

```bash
curl -X POST http://localhost:8000/api/contracts/analyze \
  -H "Authorization: Bearer <access_token>" \
  -H "Content-Type: application/json" \
  -d '{
    "document_id": "doc-uuid",
    "contract_type": "employment_contract"
  }'
```

### List Contracts

```bash
curl -X GET "http://localhost:8000/api/contracts?skip=0&limit=20" \
  -H "Authorization: Bearer <access_token>"
```

## Database Schema

**Users Table:**
- id (UUID, primary key)
- email (String, unique)
- username (String, unique)
- password_hash (String)
- full_name (String)
- company (String)
- role (Enum: user, admin)
- is_verified (Boolean)
- is_active (Boolean)
- created_at, updated_at, last_login (DateTime)

**Documents Table:**
- id (UUID, primary key)
- user_id (UUID, foreign key)
- filename (String)
- file_path (String)
- file_type (String)
- file_size (Integer)
- document_type (String)
- content (Text)
- metadata (JSONB)
- created_at, updated_at (DateTime)

**Contracts Table:**
- id (UUID, primary key)
- user_id (UUID, foreign key)
- document_id (UUID, foreign key)
- contract_type (String)
- title (String)
- summary (Text)
- hidden_clauses (Text)
- missing_clauses (Text)
- risk_score (Float)
- risk_level (String)
- suggestions (Text)
- analysis_result (JSONB)
- metadata (JSONB)
- created_at, updated_at (DateTime)

**Additional Tables:** Reports, Businesses, RiskHistory, Chats

## Error Handling

The API uses consistent error responses:

```json
{
  "success": false,
  "error_code": "ERROR_CODE",
  "message": "Error message",
  "details": {},
  "timestamp": "2024-01-15T10:30:00Z"
}
```

Common error codes:
- `INVALID_CREDENTIALS` - Invalid login credentials
- `USER_NOT_FOUND` - User not found
- `USER_ALREADY_EXISTS` - Email or username already registered
- `INVALID_TOKEN` - Invalid or expired token
- `DOCUMENT_NOT_FOUND` - Document not found
- `UNAUTHORIZED` - Unauthorized access
- `FORBIDDEN` - Forbidden access
- `INTERNAL_SERVER_ERROR` - Server error

## Testing

Run tests:

```bash
cd verilex-backend
pytest tests/
```

The deterministic-check suites (`test_url_safety.py`, `test_message_scam.py`,
`test_clause_checks.py`, `test_business_trust.py`,
`test_document_entities.py`, `test_quick_checks.py`)
run without a database or LLM key.

With coverage:

```bash
pytest --cov=. tests/
```

## Deployment

### Docker

Build image:

```bash
docker build -t verilex-ai-backend .
```

Run container:

```bash
docker run -p 8000:8000 \
  -e DATABASE_URL="postgresql://user:pass@db:5432/verilex" \
  -e REDIS_URL="redis://redis:6379" \
  verilex-ai-backend
```

### Production Checklist

- [ ] Set `DEBUG=False`
- [ ] Set `ENVIRONMENT=production`
- [ ] Generate strong `SECRET_KEY`
- [ ] Configure PostgreSQL with SSL
- [ ] Set up Redis for caching
- [ ] Configure CORS origins
- [ ] Set up logging and monitoring
- [ ] Configure rate limiting
- [ ] Set up database backups
- [ ] Configure email for notifications
- [ ] Set up SSL/TLS certificates
- [ ] Configure load balancing

## Performance Optimization

- Connection pooling configured for PostgreSQL
- Redis caching for frequently accessed data
- Async/await for non-blocking I/O
- Database query optimization with proper indexes
- Request validation at API layer
- Comprehensive error handling

## Security

- JWT-based authentication
- Password hashing with bcrypt
- SQL injection prevention via SQLAlchemy ORM
- CORS configuration
- Rate limiting ready
- Input validation with Pydantic
- Secure headers configuration

## Monitoring & Logging

- Structured logging with JSON format
- Request/response logging
- Error tracking and reporting
- Performance metrics
- Agent execution logging

## Contributing

1. Follow PEP 8 style guide
2. Write tests for new features
3. Update documentation
4. Use type hints
5. Keep functions small and focused

## License

Proprietary - VeriLex AI

## Support

For issues and questions, contact the development team.

## Roadmap

**Phase 5: Module APIs**
- Scam detection endpoints
- Business verification endpoints
- Report generation endpoints

**Phase 6: Advanced Features**
- Legal assistant chat
- Report export (PDF, JSON, DOCX)
- Settings management
- File storage integration

**Phase 7: Production**
- Comprehensive testing
- Docker deployment
- Performance optimization
- Security hardening
- Documentation completion
