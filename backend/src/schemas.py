"""Schemas for user and authentication."""

from pydantic import BaseModel, EmailStr

from src.models import UserRole


class UserCreateSchema(BaseModel):
    """Schema for user registration."""

    email: EmailStr
    password: str
    username: str


class UserLoginSchema(BaseModel):
    """Schema for user login."""

    password: str
    username: str


class UserResponseSchema(BaseModel):
    """Schema for user API response."""

    created_at: str
    email: str
    id: int
    role: UserRole
    username: str

    class Config:
        from_attributes = True


class TokenSchema(BaseModel):
    """Schema for authentication token response."""

    access_token: str
    token_type: str = "bearer"


class TranscriptSegmentSchema(BaseModel):
    """Schema for Whisper transcript segment."""

    end: float
    start: float
    text: str


class TranscriptCreateSchema(BaseModel):
    """Schema for creating a transcript from Whisper output."""

    full_text: str
    segments: list[TranscriptSegmentSchema]


class TranscriptResponseSchema(BaseModel):
    """Schema for transcript API response."""

    created_at: str
    full_text: str
    id: int
    lecture_id: int
    segments: list[dict]
    uploaded_by: int

    class Config:
        from_attributes = True


class LectureCreateSchema(BaseModel):
    """Schema for creating a lecture."""

    description: str
    title: str


class LectureResponseSchema(BaseModel):
    """Schema for lecture API response."""

    created_at: str
    created_by: int
    description: str
    id: int
    title: str

    class Config:
        from_attributes = True
