"""Database models."""

from datetime import datetime, timezone
from typing import Any
from uuid import uuid4

from sqlmodel import JSON, Column, Field, SQLModel


class Lecture(SQLModel, table=True):
    """Model representing a lecture with transcript metadata."""

    id: str = Field(default_factory=lambda: str(uuid4()), primary_key=True)
    title: str = Field(index=True)
    description: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class Collection(SQLModel, table=True):
    """Model representing a collection of lectures (e.g., a course)."""

    id: str = Field(default_factory=lambda: str(uuid4()), primary_key=True)
    name: str = Field(index=True)
    description: str | None = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class Transcript(SQLModel, table=True):
    """Model representing a lecture transcript with raw Whisper segments."""

    lecture_id: str = Field(foreign_key="lecture.id", primary_key=True)
    title: str | None = None
    collection_id: str | None = Field(
        foreign_key="collection.id", index=True, nullable=True
    )
    full_text: str
    segments: list[dict[str, Any]] = Field(default_factory=list, sa_column=Column(JSON))
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class TranscriptionJob(SQLModel, table=True):
    """Model representing a scheduled transcription job."""

    id: str = Field(default_factory=lambda: str(uuid4()), primary_key=True)
    lecture_id: str | None = Field(
        foreign_key="lecture.id",
        index=True,
        nullable=True,
        default_factory=lambda: str(uuid4()),
    )
    file_path: str
    original_filename: str
    status: str = Field(
        default="pending", index=True
    )  # pending, processing, completed, failed
    error_message: str | None = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class FileHash(SQLModel, table=True):
    """Model representing file hashes for deduplication."""

    id: str = Field(default_factory=lambda: str(uuid4()), primary_key=True)
    file_hash: str = Field(index=True, unique=True)
    file_size: int
    original_filename: str
    lecture_id: str | None = Field(foreign_key="lecture.id", nullable=True)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
