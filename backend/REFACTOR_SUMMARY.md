# Refactoring Complete: Modular + RBAC Backend

## Summary of Changes

### ✅ Architecture Refactoring
- **Monolithic → Modular**: Broke up main.py into feature-based route files
- **Route Organization**: `src/routes/` directory with auth.py, lectures.py, transcripts.py
- **Clean Separation**: Each route file contains its own handlers and exposes a `routes` list
- **Easy Extension**: Adding new features just requires creating `src/routes/feature.py`

### ✅ Authentication & Authorization
- **User Model**: Added User table with username, email, hashed_password, role, is_active
- **JWT Tokens**: Authentication via tokens with 30-min expiration
- **Role-Based Access**: ADMIN vs USER roles (enum-based)
- **Auth Middleware**: Validates JWT on all protected routes, extracts user_id
- **Public Endpoints**: `/auth/register`, `/auth/login` don't require tokens

### ✅ New Files Created
```
src/
├── auth.py                    # JWT + password hashing utilities
├── middleware.py              # Auth middleware for token validation
└── routes/
    ├── __init__.py
    ├── auth.py               # POST /auth/register, /auth/login
    ├── lectures.py           # POST /lectures (admin), GET /lectures
    └── transcripts.py        # POST /lectures/{id}/transcript (admin), GET /lectures/{id}/transcripts
```

### ✅ Updated Files
```
src/
├── models.py                 # Added User, UserRole; updated Lecture & Transcript
├── schemas.py               # Added User schemas, JWT token schema
└── database.py              # (no changes needed)

main.py                       # Refactored to use modular route imports
pyproject.toml               # Added: pyjwt, passlib[bcrypt], email-validator
```

### ✅ Database Changes
- **New User table**: Tracks all user accounts with roles
- **Lecture.created_by**: FK to user.id (who created the lecture)
- **Transcript.uploaded_by**: FK to user.id (who uploaded the transcript)
- **UserRole enum**: ADMIN | USER for role-based access

### ✅ API Endpoints

**Authentication (Public)**
- `POST /auth/register` → Register & get token
- `POST /auth/login` → Login & get token

**Lectures (Protected)**
- `POST /lectures` → Create lecture (ADMIN only)
- `GET /lectures` → Get all lectures (authenticated)

**Transcripts (Protected)**
- `POST /lectures/{id}/transcript` → Upload transcript (ADMIN only)
- `GET /lectures/{id}/transcripts` → Query transcripts (authenticated)

### ✅ Code Quality
- ✓ Imports alphabetical
- ✓ Line length 88 chars
- ✓ No `any` types
- ✓ All functions typed
- ✓ Ruff linting passes
- ✓ Pyright strict compatible

## How It Works

### Authentication Flow
1. User registers → Creates account + gets token
2. User logs in → Gets JWT token
3. Attach token to subsequent requests: `Authorization: Bearer <token>`
4. Middleware validates token → Extracts user_id → Adds to request.scope
5. Route handlers check user.role for authorization

### Authorization Flow
- **Admin Actions**: Create lectures, upload transcripts
- **Regular User**: Can only query/read public data
- **Middleware**: Returns 401 if no token, 403 if insufficient permissions

## Extensibility

### Adding New Feature Routes
```python
# 1. Create src/routes/search.py
async def search_transcripts(request) -> JSONResponse:
    user_id = request.scope.get("user_id")  # From middleware
    # ... search logic
    
routes = [
    Route("/search", search_transcripts, methods=["GET"]),
]

# 2. Update main.py
from src.routes import auth, lectures, transcripts, search

def create_app() -> Starlette:
    routes = auth.routes + lectures.routes + transcripts.routes + search.routes
```

### Adding New User Roles
```python
# In models.py
class UserRole(str, Enum):
    ADMIN = "admin"
    USER = "user"
    MODERATOR = "moderator"  # NEW

# In route handlers
if user.role not in [UserRole.ADMIN, UserRole.MODERATOR]:
    return JSONResponse({"error": "Insufficient permissions"}, status_code=403)
```

## Testing

```bash
# Verify setup
uv sync
uv run python -c "from src.routes import auth, lectures, transcripts; print('✓ Imports OK')"

# Start server
python main.py

# Test endpoints (see MODULAR_REFACTOR.md for detailed examples)
```

## Files Reference

| File | Purpose |
|------|---------|
| [main.py](main.py) | App factory + route aggregation |
| [src/models.py](src/models.py) | SQLModel definitions |
| [src/auth.py](src/auth.py) | JWT + password utilities |
| [src/middleware.py](src/middleware.py) | Auth token validation |
| [src/schemas.py](src/schemas.py) | Pydantic validation schemas |
| [src/routes/auth.py](src/routes/auth.py) | Register/login endpoints |
| [src/routes/lectures.py](src/routes/lectures.py) | Lecture CRUD |
| [src/routes/transcripts.py](src/routes/transcripts.py) | Transcript CRUD |
| [MODULAR_REFACTOR.md](MODULAR_REFACTOR.md) | Detailed architecture docs |

## Next Steps

1. **Database**: Run migrations (`uv run python main.py` creates tables on startup)
2. **Frontend Integration**: Update frontend to use auth endpoints + pass JWT tokens
3. **Admin Panel**: Add user management routes
4. **Monitoring**: Add logging/observability
5. **Deployment**: Docker, environment config

The backend is now ready for multi-user, role-based access with clean, modular architecture! 🚀

