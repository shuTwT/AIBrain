# RAG Enterprise Knowledge Base Backend

FastAPI backend for the RAG Enterprise Knowledge Base Q&A System.

## Quick Start

### 1. Install Dependencies

```bash
cd backend
pip install -e .
```

### 2. Configure Environment

```bash
cp .env.example .env
# Edit .env with your configuration
```

### 3. Run Database Migrations

```bash
alembic upgrade head
```

### 4. Start the Server

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 5. Access API Documentation

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc
- Health Check: http://localhost:8000/health

## Project Structure

```
backend/
├── app/
│   ├── main.py              # FastAPI entry point
│   ├── core/
│   │   ├── config.py        # Configuration management
│   │   └── database.py      # Database connection
│   ├── api/v1/              # API routes
│   │   ├── auth.py
│   │   ├── users.py
│   │   ├── teams.py
│   │   ├── knowledge_bases.py
│   │   ├── documents.py
│   │   ├── chat.py
│   │   └── dashboard.py
│   ├── models/              # SQLAlchemy models
│   ├── schemas/             # Pydantic schemas
│   ├── services/            # Business logic
│   ├── repositories/        # Data access layer
│   └── tasks/               # Celery async tasks
├── migrations/              # Alembic migrations
├── tests/                   # Test files
├── pyproject.toml
└── .env.example
```

## Development Status

### Phase 0 ✅ (Completed)
- [x] Project skeleton
- [x] Configuration management
- [x] Database models
- [x] Alembic migrations
- [x] API routes skeleton

### Phase 1 ✅ (Completed)
- [x] OIDC/LDAP authentication
- [x] JWT token management

### Phase 2 ✅ (Completed)
- [x] Knowledge base CRUD
- [x] Document upload and processing

### Phase 3 ✅ (Completed)
- [x] RAG Chain implementation
- [x] SSE streaming chat

### Phase 4 ✅ (Completed)
- [x] RBAC permission system

### Phase 5 ✅ (Completed)
- [x] Dashboard statistics

## API Endpoints

| Module | Method | Path | Description |
|--------|--------|------|-------------|
| **Auth** | GET | /api/auth/login | OIDC login redirect |
| | GET | /api/auth/callback | OIDC callback |
| | POST | /api/auth/login/local | Local login |
| | POST | /api/auth/register | Local user registration |
| | POST | /api/auth/refresh | Refresh token |
| | POST | /api/auth/logout | Logout |
| **Users** | GET | /api/users | List users (admin) |
| | GET | /api/users/me | Current user info |
| | PATCH | /api/users/{id} | Update user |
| **Teams** | GET | /api/teams | List teams |
| | POST | /api/teams | Create team |
| | GET | /api/teams/{id} | Get team |
| | PATCH | /api/teams/{id} | Update team |
| | DELETE | /api/teams/{id} | Delete team |
| | GET | /api/teams/{id}/members | List members |
| | POST | /api/teams/{id}/members | Add member |
| | DELETE | /api/teams/{id}/members/{user_id} | Remove member |
| **Knowledge Bases** | GET | /api/knowledge-bases | List KBs |
| | POST | /api/knowledge-bases | Create KB |
| | GET | /api/knowledge-bases/{id} | Get KB |
| | PATCH | /api/knowledge-bases/{id} | Update KB |
| | DELETE | /api/knowledge-bases/{id} | Delete KB |
| | POST | /api/knowledge-bases/{id}/reindex | Reindex KB |
| | GET | /api/knowledge-bases/{id}/members | List KB members |
| | POST | /api/knowledge-bases/{id}/members | Add KB member |
| | DELETE | /api/knowledge-bases/{id}/members/{user_id} | Remove member |
| **Documents** | GET | /api/documents/knowledge-bases/{kb_id}/documents | List docs |
| | POST | /api/documents/knowledge-bases/{kb_id}/documents/upload | Upload doc |
| | GET | /api/documents/{id} | Get doc |
| | DELETE | /api/documents/{id} | Delete doc |
| | POST | /api/documents/{id}/reindex | Reindex doc |
| | GET | /api/documents/{id}/chunks | Get chunks |
| | GET | /api/documents/{id}/download | Download doc |
| **Chat** | POST | /api/chat/sessions | Create session |
| | GET | /api/chat/sessions | List sessions |
| | GET | /api/chat/sessions/{id} | Get session |
| | DELETE | /api/chat/sessions/{id} | Delete session |
| | POST | /api/chat/sessions/{id}/messages | Send message (SSE) |
| | GET | /api/chat/sessions/{id}/export | Export session |
| **Dashboard** | GET | /api/dashboard/stats | Statistics |
| | GET | /api/dashboard/trends | Trends data |
