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
    id: str
    lecture_id: str
    segments: list[dict]

    class Config:
        from_attributes = True


class TranscriptDetailsSchema(BaseModel):
    """Schema for transcript details (metadata only, no fulltext/segments)."""

    id: str
    lecture_id: str
    title: str | None
    collection_id: str | None
    created_at: str
    updated_at: str

    class Config:
        from_attributes = True


class TranscriptSegmentsSchema(BaseModel):
    """Schema for transcript segments only."""

    id: str
    segments: list[dict]

    class Config:
        from_attributes = True


class TranscriptFulltextSchema(BaseModel):
    """Schema for transcript fulltext only."""

    id: str
    full_text: str

    class Config:
        from_attributes = True


class TranscriptUpdateLabelsSchema(BaseModel):
    """Schema for updating transcript labels (title and collection_id)."""

    title: str | None = None
    collection_id: str | None = None


class TranscriptSegmentUpdateSchema(BaseModel):
    """Schema for updating a specific segment in a transcript."""

    segment_index: int
    new_text: str


class CollectionCreateSchema(BaseModel):
    """Schema for creating a collection."""

    name: str
    description: str | None = None


class CollectionResponseSchema(BaseModel):
    """Schema for collection API response."""

    id: str
    name: str
    description: str | None
    created_at: str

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
    id: str
    title: str

    class Config:
        from_attributes = True
