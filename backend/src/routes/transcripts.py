"""Transcript routes."""

from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import select
from starlette.responses import JSONResponse
from starlette.routing import Route

from src.database import get_session
from src.models import Lecture, Transcript
from src.schemas import TranscriptCreateSchema


async def create_transcript(request) -> JSONResponse:
    """
    tags:
      - Transcripts
    summary: Upload transcript for a lecture
    parameters:
      - name: lecture_id
        in: path
        required: true
        schema:
          type: integer
    requestBody:
      required: true
      content:
        application/json:
          schema:
            type: object
            properties:
              full_text:
                type: string
              segments:
                type: array
                items:
                  type: object
                  properties:
                    start:
                      type: number
                    end:
                      type: number
                    text:
                      type: string
            required:
              - full_text
              - segments
    responses:
      201:
        description: Transcript successfully created
      400:
        description: Invalid request parameters
      404:
        description: Lecture not found
    """
    route_params = request.scope.get("path_params", {})
    lecture_id_param = route_params.get("lecture_id")

    if not lecture_id_param:
        return JSONResponse(
            {"error": "lecture_id is required"},
            status_code=400,
        )

    try:
        lecture_id = int(lecture_id_param)
    except ValueError:
        return JSONResponse(
            {"error": "lecture_id must be an integer"},
            status_code=400,
        )

    session_gen = get_session()
    session: AsyncSession = await session_gen.__anext__()

    try:
        # Verify lecture exists
        result = await session.execute(select(Lecture).where(Lecture.id == lecture_id))
        lecture = result.scalar_one_or_none()
        if not lecture:
            return JSONResponse(
                {"error": f"Lecture with id {lecture_id} not found"},
                status_code=404,
            )

        body = await request.json()
        transcript_data = TranscriptCreateSchema(**body)

        segments_dict = [seg.model_dump() for seg in transcript_data.segments]
        transcript = Transcript(
            lecture_id=lecture_id,
            full_text=transcript_data.full_text,
            segments=segments_dict,
        )
        session.add(transcript)
        await session.commit()
        await session.refresh(transcript)

        return JSONResponse(
            {
                "created_at": transcript.created_at.isoformat(),
                "full_text": transcript.full_text,
                "id": transcript.id,
                "lecture_id": transcript.lecture_id,
                "segments": transcript.segments,
            },
            status_code=201,
        )
    finally:
        await session.close()


async def get_transcripts(request) -> JSONResponse:
    """
    tags:
      - Transcripts
    summary: Retrieve transcripts for a specific lecture
    parameters:
      - name: lecture_id
        in: path
        required: true
        schema:
          type: integer
    responses:
      200:
        description: List of transcripts for the lecture
        content:
          application/json:
            schema:
              type: array
              items:
                type: object
                properties:
                  id:
                    type: integer
                  lecture_id:
                    type: integer
                  full_text:
                    type: string
                  segments:
                    type: array
                  created_at:
                    type: string
                    format: date-time
      400:
        description: Invalid request parameters
    """
    route_params = request.scope.get("path_params", {})
    lecture_id_param = route_params.get("lecture_id")

    if not lecture_id_param:
        return JSONResponse(
            {"error": "lecture_id is required"},
            status_code=400,
        )

    try:
        lecture_id = int(lecture_id_param)
    except ValueError:
        return JSONResponse(
            {"error": "lecture_id must be an integer"},
            status_code=400,
        )

    session_gen = get_session()
    session: AsyncSession = await session_gen.__anext__()

    try:
        result = await session.execute(
            select(Transcript).where(Transcript.lecture_id == lecture_id)
        )
        transcripts = result.scalars().all()

        return JSONResponse(
            [
                {
                    "created_at": t.created_at.isoformat(),
                    "full_text": t.full_text,
                    "id": t.id,
                    "lecture_id": t.lecture_id,
                    "segments": t.segments,
                }
                for t in transcripts
            ],
        )
    finally:
        await session.close()


routes = [
    Route("/lectures/{lecture_id}/transcript", create_transcript, methods=["POST"]),
    Route("/lectures/{lecture_id}/transcripts", get_transcripts, methods=["GET"]),
]
