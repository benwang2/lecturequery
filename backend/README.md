# lecturequery Backend

Python 3.13+ async backend for processing and storing lecture transcriptions.

## Tech Stack

- **Framework**: Starlette + Uvicorn (async ASGI)
- **ORM**: SQLModel (async SQLAlchemy + Pydantic)
- **Database**: SQLite with aiosqlite
- **Type Checking**: Pyright (strict mode)
- **Linting**: Ruff
- **Testing**: Pytest + pytest-asyncio
- **Transcription**: Faster-Whisper

## Setup

```bash
# Install dependencies
uv sync

# Run migrations (creates database tables)
python -c "import asyncio; from src.database import init_db; asyncio.run(init_db())"

# Start development server
python main.py
# Or with uvicorn directly
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

## Project Structure

```
backend/
├── main.py               # Starlette app & routes
├── src/
│   ├── __init__.py
│   ├── models.py         # SQLModel database models
│   ├── database.py       # Async database engine & session management
│   └── schemas.py        # Pydantic request/response schemas
├── pyproject.toml        # Dependencies & configs
└── README.md
```

## API Endpoints

### Create Lecture
```bash
POST /lectures
Content-Type: application/json

{
  "title": "Python Fundamentals",
  "description": "Introduction to Python programming"
}

# Response (201)
{
  "id": 1,
  "title": "Python Fundamentals",
  "description": "Introduction to Python programming",
  "created_at": "2026-01-16T12:00:00"
}
```

### Create Transcript
```bash
POST /lectures/1/transcript
Content-Type: application/json

{
  "full_text": "Welcome to the lecture. Today we'll cover...",
  "segments": [
    {
      "start": 0.0,
      "end": 5.2,
      "text": "Welcome to the lecture."
    },
    {
      "start": 5.2,
      "end": 12.5,
      "text": "Today we'll cover..."
    }
  ]
}

# Response (201)
{
  "id": 1,
  "lecture_id": 1,
  "full_text": "Welcome to the lecture. Today we'll cover...",
  "segments": [
    {
      "start": 0.0,
      "end": 5.2,
      "text": "Welcome to the lecture."
    },
    {
      "start": 5.2,
      "end": 12.5,
      "text": "Today we'll cover..."
    }
  ]
}
```

## Testing

```bash
# Run all tests
pytest

# Run with verbose output
pytest -v

# Run specific test file
pytest tests/test_api.py
```

## Type Checking

```bash
# Check types with Pyright
task lint

# Or directly
pyright src/ main.py
```

## Code Quality

```bash
# Format code
task fmt

# Lint and fix
ruff check --fix .
```

## Database Schema

### Lecture Table
- `id` (int): Primary key
- `title` (str): Lecture title
- `description` (str): Lecture description
- `created_at` (datetime): Creation timestamp

### Transcript Table
- `id` (int): Primary key
- `lecture_id` (int): Foreign key to Lecture
- `full_text` (str): Complete transcribed text
- `segments` (JSON): List of Whisper segments with timing and text

## Notes

- Database is SQLite with async support via `aiosqlite`
- All models use strict type hints (Pyright strict mode)
- Requests/responses validated with Pydantic schemas
- Segments are stored as JSON for flexible querying later
