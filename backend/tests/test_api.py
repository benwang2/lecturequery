"""Tests for lecturequery API endpoints."""

import pytest

from src.database import engine, init_db
from src.models import Lecture, Transcript


@pytest.mark.asyncio
async def test_init_db() -> None:
    """Test database initialization."""
    await init_db()
    # If no exception, database tables were created
    assert engine is not None


@pytest.mark.asyncio
async def test_lecture_model() -> None:
    """Test Lecture model creation."""
    lecture = Lecture(
        title="Test Lecture",
        description="A test lecture",
    )
    assert lecture.title == "Test Lecture"
    assert lecture.description == "A test lecture"
    assert lecture.id is None  # Not yet persisted


@pytest.mark.asyncio
async def test_transcript_model() -> None:
    """Test Transcript model with segments."""
    segments = [
        {"start": 0.0, "end": 5.0, "text": "Hello"},
        {"start": 5.0, "end": 10.0, "text": "World"},
    ]
    transcript = Transcript(
        lecture_id=1,
        full_text="Hello World",
        segments=segments,
    )
    assert transcript.full_text == "Hello World"
    assert len(transcript.segments) == 2
    assert transcript.segments[0]["text"] == "Hello"
