# Backend Refactoring: Modular Architecture & RBAC

## Overview

The backend has been refactored into a modular, extensible architecture with role-based access control (RBAC). The project now follows best practices for large-scale applications.

## New Architecture

### Directory Structure

```
backend/
├── main.py                     # App factory + initialization
├── src/
│   ├── __init__.py
│   ├── models.py               # SQLModel: User, Lecture, Transcript
│   ├── database.py             # Async SQLite setup
│   ├── schemas.py              # Pydantic schemas (user + transcript)
│   ├── auth.py                 # Authentication utilities (JWT, hashing)
│   ├── middleware.py           # Auth middleware (JWT validation)
│   └── routes/                 # Modular route handlers
│       ├── __init__.py
│       ├── auth.py             # POST /auth/register, /auth/login
│       ├── lectures.py         # POST /lectures (admin), GET /lectures
│       └── transcripts.py      # POST /lectures/{id}/transcript (admin), GET /lectures/{id}/transcripts
├── tests/
│   └── test_api.py
├── pyproject.toml              # Updated with JWT, auth, email-validator
└── README.md
```

## Key Features

### 1. **User Authentication**
- Registration: `POST /auth/register`
- Login: `POST /auth/login`
- JWT tokens for stateless authentication
- Password hashing with bcrypt
- EmailStr validation

### 2. **Role-Based Access Control (RBAC)**

**Admin Users:**
- Create lectures: `POST /lectures`
- Upload transcripts: `POST /lectures/{id}/transcript`
- Automatically tracked via `created_by` and `uploaded_by` fields

**Regular Users:**
- Query all lectures: `GET /lectures`
- Query transcripts for a lecture: `GET /lectures/{id}/transcripts`
- Cannot create lectures or transcripts

### 3. **Authentication Middleware**
- Validates JWT tokens on all protected routes
- Extracts user_id from token payload
- Public routes: `/auth/login`, `/auth/register`, `/docs`
- Returns 401 for missing/invalid tokens
- Returns 403 for insufficient permissions

### 4. **Modular Routes**
Each feature area has its own route file:
- `src/routes/auth.py` - User auth endpoints
- `src/routes/lectures.py` - Lecture CRUD endpoints  
- `src/routes/transcripts.py` - Transcript CRUD endpoints

Adding new features: Just create `src/routes/feature.py` and import routes in `main.py`.

## New Models

### User Model
```python
id: int (PK)
username: str (unique, indexed)
email: str (unique, indexed)
hashed_password: str
role: UserRole (admin | user)  # ENUM
is_active: bool
created_at: datetime
```

### Updated Lecture Model
```python
id: int (PK)
title: str (indexed)
description: str
created_by: int (FK → user.id)  # Track who created it
created_at: datetime
```

### Updated Transcript Model
```python
id: int (PK)
lecture_id: int (FK → lecture.id)
full_text: str
segments: list[dict] (JSON)
uploaded_by: int (FK → user.id)  # Track who uploaded it
created_at: datetime
```

## API Endpoints

### Authentication

**Register User**
```bash
POST /auth/register
{
  "username": "johndoe",
  "email": "john@example.com",
  "password": "securepass123"
}

Response (201):
{
  "access_token": "eyJ0...",
  "token_type": "bearer",
  "user": {
    "id": 1,
    "username": "johndoe",
    "email": "john@example.com",
    "role": "user"
  }
}
```

**Login User**
```bash
POST /auth/login
{
  "username": "johndoe",
  "password": "securepass123"
}

Response (200):
{
  "access_token": "eyJ0...",
  "token_type": "bearer"
}
```

### Lectures (Admin Only)

**Create Lecture**
```bash
POST /lectures
Authorization: Bearer <token>
{
  "title": "Python Fundamentals",
  "description": "Learn Python basics"
}

Response (201): Created lecture with created_by = current user
```

**Get All Lectures**
```bash
GET /lectures
Authorization: Bearer <token>

Response (200): Array of all lectures
```

### Transcripts (Admin Only)

**Create Transcript**
```bash
POST /lectures/{lecture_id}/transcript
Authorization: Bearer <token>
{
  "full_text": "Lecture content...",
  "segments": [
    {"start": 0, "end": 5, "text": "Intro"}
  ]
}

Response (201): Created transcript with uploaded_by = current user
```

**Get Lecture Transcripts**
```bash
GET /lectures/{lecture_id}/transcripts
Authorization: Bearer <token>

Response (200): Array of transcripts for the lecture
```

## Security Features

1. **JWT Authentication**: Stateless, secure token-based auth
2. **Password Hashing**: bcrypt with passlib
3. **Role-Based Authorization**: Admin vs User roles
4. **Email Validation**: EmailStr ensures valid email format
5. **Token Expiration**: 30-minute default (configurable)
6. **Middleware Protection**: Auth required on all endpoints except public routes

## Dependencies Added

```toml
email-validator>=2.1.0   # Email validation
passlib[bcrypt]>=1.7.4   # Password hashing
pyjwt>=2.8.1            # JWT token creation/validation
```

## Testing

```bash
cd backend

# Install dependencies
uv sync

# Test imports
uv run python -c "from src.routes import auth, lectures, transcripts; print('✓ OK')"

# Start server
python main.py
```

### Manual Testing

```bash
# 1. Register a user
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "username": "admin1",
    "email": "admin@example.com",
    "password": "admin123"
  }'

# 2. Login (get token)
TOKEN=$(curl -s -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "username": "admin1",
    "password": "admin123"
  }' | jq -r '.access_token')

# 3. Create a lecture (admin)
curl -X POST http://localhost:8000/lectures \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Test Lecture",
    "description": "Test"
  }'

# 4. Upload a transcript (admin)
curl -X POST http://localhost:8000/lectures/1/transcript \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "full_text": "Sample transcript",
    "segments": [{"start": 0, "end": 5, "text": "Sample"}]
  }'

# 5. Get all lectures
curl -X GET http://localhost:8000/lectures \
  -H "Authorization: Bearer $TOKEN"
```

## Next Steps

1. **Admin Panel**: Create routes to manage user roles
2. **User Management**: GET /users (admin), DELETE /users/{id} (admin)
3. **Audio Upload**: Integrate Faster-Whisper with file upload
4. **Search**: Add full-text search on transcripts
5. **Pagination**: Add limit/offset to GET endpoints
6. **Rate Limiting**: Prevent abuse with request limiting
7. **CORS**: Configure for frontend integration
8. **Tests**: Expand test suite with RBAC tests

## Code Quality

✓ All imports alphabetical (ruff)
✓ Line length: 88 characters
✓ No `any` types - explicit types throughout
✓ Pyright strict mode compatible
✓ Ruff linting: All checks pass
✓ Type hints on all functions

