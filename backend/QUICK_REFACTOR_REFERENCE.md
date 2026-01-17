# Transcript Refactoring - Quick Reference

## What Changed

The Transcript model was refactored to enforce a one-to-one relationship with Lecture. Instead of having both a UUID `id` and a foreign key `lecture_id`, the `lecture_id` is now the primary key.

## Key Points

### Before
- Transcript had separate UUID `id` and `lecture_id` FK
- API paths: `/transcripts/{transcript_id}/...`
- Suggested multiple transcripts per lecture
- Redundant database column

### After
- Transcript primary key is `lecture_id` (FK to Lecture)
- API paths: `/lectures/{lecture_id}/transcript/...`
- Enforces exactly one transcript per lecture
- Cleaner, more efficient schema

## API Usage

### Creating a Transcript
```bash
POST /lectures/{lecture_id}/transcript
{
  "full_text": "...",
  "segments": [...]
}
```

**Status Codes:**
- `201` - Success
- `404` - Lecture not found
- `409` - Transcript already exists for this lecture

### Getting Transcript Data
```bash
# Full transcript
GET /lectures/{lecture_id}/transcript

# Metadata only
GET /lectures/{lecture_id}/transcript/details

# Segments only
GET /lectures/{lecture_id}/transcript/segments

# Fulltext only
GET /lectures/{lecture_id}/transcript/fulltext
```

### Updating Transcript
```bash
# Update title/collection
PUT /lectures/{lecture_id}/transcript/labels
{"title": "...", "collection_id": "..."}

# Update specific segment
PUT /lectures/{lecture_id}/transcript/segments
{"segment_index": 0, "new_text": "..."}
```

## Response Format

All transcript responses now use `lecture_id` as the identifier (no separate `id` field):

```json
{
  "lecture_id": "uuid-string",
  "title": "Custom title",
  "collection_id": "collection-uuid",
  "full_text": "...",
  "segments": [...],
  "created_at": "2026-...",
  "updated_at": "2026-..."
}
```

## Database Schema Impact

| Property | Before | After |
|----------|--------|-------|
| Primary Key | UUID `id` | `lecture_id` (FK) |
| Foreign Key | `lecture_id` (indexed) | (same, now PK) |
| One-to-One | Soft constraint | Hard constraint (schema-level) |
| Query Type | Filter + scalar | Direct GET by PK |

## Migration

If upgrading from old schema:
1. Backup existing data
2. Drop and recreate tables (or use SQLAlchemy migration tool)
3. No data transformation needed - structure is simpler, not removing data

## Testing

Test files updated to use UUID strings for `lecture_id`:
```python
from uuid import uuid4
lecture_id = str(uuid4())
transcript = Transcript(
    lecture_id=lecture_id,
    full_text="...",
    segments=[...]
)
```

## Files Modified

1. `src/models.py` - Transcript model
2. `src/routes/transcripts.py` - All 7 endpoints
3. `backend/README.md` - API documentation
4. `tests/test_api.py` - Test fixtures
5. `backend/REFACTOR_COMPLETION_SUMMARY.md` - Detailed summary
6. `backend/REFACTOR_TRANSCRIPT_MODEL.md` - Before/after comparison

## Questions?

Refer to:
- `REFACTOR_COMPLETION_SUMMARY.md` for detailed changes
- `REFACTOR_TRANSCRIPT_MODEL.md` for before/after code examples
- `README.md` API Endpoints section for usage examples
