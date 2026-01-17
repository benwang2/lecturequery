"""Database models."""

from datetime import datetime
from typing import Any

from sqlmodel import JSON, Column, Field, SQLModel


class Lecture(SQLModel, table=True):
    """Model representing a lecture with transcript metadata."""

    id: int | None = Field(default=None, primary_key=True)
    title: str = Field(index=True)
    description: str
    created_at: datetime = Field(default_factory=datetime.utcnow)


class TranscriptSegment(SQLModel):
    """Pydantic model for Whisper transcript segments."""

    end: float
    start: float
    text: str


class Transcript(SQLModel, table=True):
    """Model representing a lecture transcript with raw Whisper segments."""

    id: int | None = Field(default=None, primary_key=True)
    lecture_id: int = Field(foreign_key="lecture.id", index=True)
    full_text: str
    segments: list[dict[str, Any]] = Field(default_factory=list, sa_column=Column(JSON))
    created_at: datetime = Field(default_factory=datetime.utcnow)
