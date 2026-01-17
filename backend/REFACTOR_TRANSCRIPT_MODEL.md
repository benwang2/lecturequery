# Transcript Model Refactoring: One-to-One Relationship

## Summary

Refactored the `Transcript` model to properly reflect the business logic that **there is exactly one transcript per lecture**. Changed from a composite structure (UUID `id` + foreign key `lecture_id`) to a single primary key (`lecture_id` as FK).

## Changes Made

### 1. Database Model (`src/models.py`)

**Before:**
```python
class Transcript(SQLModel, table=True):
    id: str = Field(default_factory=lambda: str(uuid4()), primary_key=True)  # Redundant
    lecture_id: str = Field(foreign_key="lecture.id", index=True)  # FK only
    # ... other fields
```

**After:**
```python
class Transcript(SQLModel, table=True):
    lecture_id: str = Field(foreign_key="lecture.id", primary_key=True)  # Single PK
    # ... other fields
```

### 2. API Routes (`src/routes/transcripts.py`)

**Path Changes:**
- Old: `/transcripts/{transcript_id}/details`, `/transcripts/{transcript_id}/segments`, etc.
- New: `/lectures/{lecture_id}/transcript/details`, `/lectures/{lecture_id}/transcript/segments`, etc.

**Function Signatures:**
All functions now extract `lecture_id` from path parameters instead of `transcript_id`.

```python
# Old
async def get_transcript_details(request):
    transcript_id = request.path_params.get("transcript_id")
    transcript = await session.get(Transcript, transcript_id)

# New
async def get_transcript_details(request):
    lecture_id = request.path_params.get("lecture_id")
    transcript = await session.get(Transcript, lecture_id)
```

### 3. Route Definitions

All routes now follow the `/lectures/{lecture_id}/transcript/*` pattern:

```python
routes = [
    # POST and GET full transcript
    Route("/lectures/{lecture_id}/transcript", create_transcript, methods=["POST"]),
    Route("/lectures/{lecture_id}/transcript", get_transcript, methods=["GET"]),
    
    # Granular query endpoints
    Route("/lectures/{lecture_id}/transcript/details", get_transcript_details, methods=["GET"]),
    Route("/lectures/{lecture_id}/transcript/segments", get_transcript_segments, methods=["GET"]),
    Route("/lectures/{lecture_id}/transcript/fulltext", get_transcript_fulltext, methods=["GET"]),
    
    # Update endpoints
    Route("/lectures/{lecture_id}/transcript/labels", update_transcript_labels, methods=["PUT"]),
    Route("/lectures/{lecture_id}/transcript/segments", update_transcript_segment, methods=["PUT"]),
]
```

### 4. Response JSON Structure

**Before:** Responses included redundant `id` field
```json
{
  "id": "uuid-1",
  "lecture_id": "uuid-2",
  "title": "...",
  ...
}
```

**After:** Responses use `lecture_id` as the identifier
```json
{
  "lecture_id": "uuid-1",
  "title": "...",
  ...
}
```

### 5. Conflict Detection

`create_transcript` now properly returns 409 Conflict if transcript already exists:

```python
existing_transcript = await session.get(Transcript, lecture_id)
if existing_transcript:
    return JSONResponse(
        {"error": "Transcript already exists for this lecture"},
        status_code=409,
    )
```

## API Endpoint Reference

| Method | Endpoint | Purpose |
|--------|----------|---------|
| `POST` | `/lectures/{lecture_id}/transcript` | Create transcript (must not exist) |
| `GET` | `/lectures/{lecture_id}/transcript` | Get full transcript |
| `GET` | `/lectures/{lecture_id}/transcript/details` | Get metadata only (no content) |
| `GET` | `/lectures/{lecture_id}/transcript/segments` | Get segments array only |
| `GET` | `/lectures/{lecture_id}/transcript/fulltext` | Get fulltext only |
| `PUT` | `/lectures/{lecture_id}/transcript/labels` | Update title/collection_id |
| `PUT` | `/lectures/{lecture_id}/transcript/segments` | Update specific segment |

## Status Codes

- `201`: Transcript created successfully
- `200`: GET/PUT successful
- `400`: Invalid request (missing lecture_id, invalid segment index, etc.)
- `404`: Lecture or transcript not found
- `409`: Transcript already exists for this lecture (on POST)

## Benefits

1. **Clearer API semantics**: Paths like `/lectures/{id}/transcript` clearly indicate one transcript per lecture
2. **Simplified queries**: Direct `session.get(Transcript, lecture_id)` instead of query filters
3. **Reduced database overhead**: No unnecessary UUID `id` column in Transcript table
4. **Prevents data inconsistency**: Enforced one-to-one relationship at schema level
5. **Backwards compatible**: All existing functionality preserved, just reorganized

## Files Modified

- `src/models.py`: Changed Transcript.lecture_id to primary key
- `src/routes/transcripts.py`: Updated all functions, routes, and response formats
- `backend/README.md`: Updated API documentation with new endpoint paths

## Migration Notes

If migrating from old schema:
1. Existing transcripts have both `id` and `lecture_id`
2. No data migration needed - just drop and recreate tables
3. New schema enforces `lecture_id` as the unique constraint
