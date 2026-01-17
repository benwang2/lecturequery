# lecturequery Backend

Python 3.13+ async backend for processing and storing lecture transcriptions. **Single-user, self-hosted application with no authentication.**

## Architecture

This is a self-hosted, single-user backend with no user management or authentication layers. All endpoints are publicly accessible within your private network/machine.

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

All endpoints are public. No authentication or authorization required.

### Lecture Endpoints

#### List Lectures
```bash
GET /lectures
# Response (200): List of all lectures
```

#### Create Lecture
```bash
POST /lectures
Content-Type: application/json

{
  "title": "Python Fundamentals",
  "description": "Introduction to Python programming"
}
# Response (201): Created lecture with UUID id
```

### Transcript Endpoints

Note: There is exactly one transcript per lecture, keyed by `lecture_id`.

#### Create Transcript
```bash
POST /lectures/{lecture_id}/transcript
Content-Type: application/json

{
  "full_text": "Welcome to the lecture...",
  "segments": [
    {"start": 0.0, "end": 5.2, "text": "Welcome to the lecture."},
    {"start": 5.2, "end": 12.5, "text": "Today we'll cover..."}
  ]
}
# Response (201): Full transcript with metadata
# Response (404): Lecture not found
# Response (409): Transcript already exists for this lecture
```

#### Get Full Transcript
```bash
GET /lectures/{lecture_id}/transcript
# Response (200): Complete transcript with full_text, segments, metadata
# Response (404): Transcript not found
```

#### Get Transcript Details (Metadata Only)
```bash
GET /lectures/{lecture_id}/transcript/details
# Response (200): {lecture_id, title, collection_id, created_at, updated_at}
# Response (404): Transcript not found
```

#### Get Transcript Segments Only
```bash
GET /lectures/{lecture_id}/transcript/segments
# Response (200): {lecture_id, segments: [...]}
# Response (404): Transcript not found
```

#### Get Transcript Fulltext Only
```bash
GET /lectures/{lecture_id}/transcript/fulltext
# Response (200): {lecture_id, full_text: "..."}
# Response (404): Transcript not found
```

#### Update Transcript Labels
```bash
PUT /lectures/{lecture_id}/transcript/labels
Content-Type: application/json

{
  "title": "Optional custom title",
  "collection_id": "optional-collection-uuid"
}
# Response (200): Updated transcript metadata
# Response (404): Transcript not found
```

#### Update Transcript Segment
```bash
PUT /lectures/{lecture_id}/transcript/segments
Content-Type: application/json

{
  "segment_index": 0,
  "new_text": "Updated segment text"
}
# Automatically rebuilds full_text from all segments
# Response (200): Updated segment and metadata
# Response (400): Invalid segment index
# Response (404): Transcript not found
```

### Collection Endpoints

#### Create Collection
```bash
POST /collections
Content-Type: application/json

{
  "name": "CS101 - Introduction to Computer Science",
  "description": "Foundational CS concepts"
}
# Response (201): Created collection with UUID id
```

#### List Collections
```bash
GET /collections
# Response (200): All collections
```

#### Get Collection Details
```bash
GET /collections/{collection_id}
# Response (200): Specific collection
# Response (404): Collection not found
```

#### Update Collection
```bash
PUT /collections/{collection_id}
Content-Type: application/json

{
  "name": "Updated name",
  "description": "Updated description"
}
# Response (200): Updated collection
# Response (404): Collection not found
```

### Upload & Transcription Endpoints

#### Upload File for Transcription
```bash
POST /uploads
Content-Type: multipart/form-data

file: (mp3, mp4, wav, m4a, or flac audio file)
lecture_id: (UUID of lecture to associate)

# Response (202): {job_id, status: "pending", message: "..."}
# Response (409): {duplicate: true, original_lecture_id: "...", message: "..."}
# Response (400): Invalid file format
```

#### Check Transcription Job Status
```bash
GET /uploads/jobs/{job_id}
# Response (200): {id, lecture_id, status, created_at, updated_at}
# status: pending | processing | completed | failed
```

## API Documentation

- **Swagger UI**: http://localhost:8000/docs
- **OpenAPI Schema**: http://localhost:8000/schema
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
- `created_at` (datetime): Creation timestamp

## Notes

- **Single-user**: No user accounts, no authentication, no permissions
- **Self-hosted**: Run on your own machine/network, keep data private
- **Database**: SQLite with async support via `aiosqlite`
- **Strict types**: All code passes Pyright strict mode type checking
- **Validation**: All requests/responses validated with Pydantic schemas
- **Segments**: Stored as JSON for flexible querying and editing
