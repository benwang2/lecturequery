# Quick Reference: Backend Setup

## Files Created ✓

| File | Purpose |
|------|---------|
| `main.py` | Starlette app with POST /lectures and POST /lectures/{id}/transcript endpoints |
| `src/models.py` | SQLModel database models (Lecture, Transcript, TranscriptSegment) |
| `src/database.py` | Async SQLite setup (create_async_engine, get_session, init_db) |
| `src/schemas.py` | Pydantic validation schemas for API requests/responses |
| `src/__init__.py` | Package initialization |
| `tests/test_api.py` | Unit tests for models and database |
| `README.md` | API documentation with endpoint examples |
| `IMPLEMENTATION.md` | Detailed implementation summary |
| `test-api.sh` | Shell script with cURL examples |

## Updated Files ✓

| File | Changes |
|------|---------|
| `pyproject.toml` | Added: aiosqlite, sqlalchemy, sqlmodel, uvicorn, pytest-asyncio |

## Quick Commands

```bash
# Install dependencies
cd backend
uv sync

# Start server
python main.py

# Run tests
pytest tests/test_api.py -v

# Check code quality
ruff check src/ main.py  # Should pass
pyright src/ main.py      # Type checking

# Format code (if needed)
ruff format src/ main.py
```

## API Endpoints

### Create Lecture
```
POST /lectures
Content-Type: application/json

Request:
{
  "title": "string",
  "description": "string"
}

Response (201):
{
  "id": integer,
  "title": "string",
  "description": "string",
  "created_at": "ISO8601 timestamp"
}
```

### Create Transcript
```
POST /lectures/{lecture_id}/transcript
Content-Type: application/json

Request:
{
  "full_text": "string",
  "segments": [
    {
      "start": float,
      "end": float,
      "text": "string"
    }
  ]
}

Response (201):
{
  "id": integer,
  "lecture_id": integer,
  "full_text": "string",
  "segments": [...]
}

Error Responses:
- 400: Invalid request body
- 404: Lecture not found
```

## Key Design Decisions

1. **Async-first**: All database operations use asyncio + aiosqlite
2. **Type Safety**: 100% type hints, Pyright strict mode
3. **JSON Segments**: Whisper segments stored as JSON for flexible queries
4. **Foreign Keys**: Lecture existence verified before transcript creation
5. **Error Handling**: Explicit status codes (400, 404, 201)
6. **Session Management**: AsyncSession in try/finally for cleanup

## Testing the API

With the server running on localhost:8000:

```bash
# Option 1: Use the provided script
bash test-api.sh

# Option 2: Manual cURL
# Create lecture
curl -X POST http://localhost:8000/lectures \
  -H "Content-Type: application/json" \
  -d '{
    "title": "My Lecture",
    "description": "Test description"
  }'

# Create transcript (replace {id} with actual lecture ID)
curl -X POST http://localhost:8000/lectures/1/transcript \
  -H "Content-Type: application/json" \
  -d '{
    "full_text": "Sample transcript",
    "segments": [
      {"start": 0, "end": 5, "text": "Sample"}
    ]
  }'
```

## Next Steps

- [ ] Add GET endpoints to retrieve lectures and transcripts
- [ ] Integrate Faster-Whisper for audio processing
- [ ] Add CORS middleware for frontend integration
- [ ] Setup WebSocket for real-time transcription progress
- [ ] Add request validation error handlers
- [ ] Deploy with Docker
