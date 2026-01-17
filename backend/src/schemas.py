"""Schemas for request/response validation."""

from pydantic import BaseModel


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

    class Config:
        from_attributes = True


class LectureCreateSchema(BaseModel):
    """Schema for creating a lecture."""

    description: str
    title: str


class LectureResponseSchema(BaseModel):
    """Schema for lecture API response."""

    created_at: str
    description: str
    id: int
    title: str

    class Config:
        from_attributes = True
