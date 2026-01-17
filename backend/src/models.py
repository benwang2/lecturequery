"""Database models."""

from datetime import datetime
from enum import Enum
from typing import Any

from sqlmodel import JSON, Column, Field, SQLModel


class UserRole(str, Enum):
    """User roles for access control."""

    ADMIN = "admin"
    USER = "user"


class User(SQLModel, table=True):
    """Model representing a user account."""

    id: int | None = Field(default=None, primary_key=True)
    username: str = Field(unique=True, index=True)
    email: str = Field(unique=True, index=True)
    hashed_password: str
    role: UserRole = Field(default=UserRole.USER)
    is_active: bool = Field(default=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)


class Lecture(SQLModel, table=True):
    """Model representing a lecture with transcript metadata."""

    id: int | None = Field(default=None, primary_key=True)
    title: str = Field(index=True)
    description: str
    created_by: int = Field(foreign_key="user.id")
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
    segments: list[dict[str, Any]] = Field(
        default_factory=list, sa_column=Column(JSON)
    )
    uploaded_by: int = Field(foreign_key="user.id")
    created_at: datetime = Field(default_factory=datetime.utcnow)
