"""Transcript routes."""

from sqlalchemy.ext.asyncio import AsyncSession
from starlette.responses import JSONResponse
from starlette.routing import Route

from src.database import get_session
from src.models import Lecture, Transcript
from src.schemas import (
    TranscriptCreateSchema,
    TranscriptSegmentUpdateSchema,
    TranscriptUpdateLabelsSchema,
)


async def create_transcript(request) -> JSONResponse:  # type: ignore[no-untyped-def]
    """
    tags:
      - Transcripts
    summary: Upload transcript for a lecture
    parameters:
      - name: lecture_id
        in: path
        required: true
        schema:
          type: string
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
      409:
        description: Transcript already exists for this lecture
    """
    route_params = request.scope.get("path_params", {})
    lecture_id = route_params.get("lecture_id")

    if not lecture_id:
        return JSONResponse(
            {"error": "lecture_id is required"},
            status_code=400,
        )

    session_gen = get_session()
    session: AsyncSession = await session_gen.__anext__()

    try:
        # Verify lecture exists
        lecture = await session.get(Lecture, lecture_id)
        if not lecture:
            return JSONResponse(
                {"error": f"Lecture with id {lecture_id} not found"},
                status_code=404,
            )

        # Check if transcript already exists for this lecture
        existing_transcript = await session.get(Transcript, lecture_id)
        if existing_transcript:
            return JSONResponse(
                {"error": "Transcript already exists for this lecture"},
                status_code=409,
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
                "lecture_id": transcript.lecture_id,
                "title": transcript.title,
                "collection_id": transcript.collection_id,
                "full_text": transcript.full_text,
                "segments": transcript.segments,
                "created_at": transcript.created_at.isoformat(),
                "updated_at": transcript.updated_at.isoformat(),
            },
            status_code=201,
        )
    except Exception as e:
        return JSONResponse(
            {"error": str(e)},
            status_code=400,
        )
    finally:
        await session.close()


async def get_transcript(request) -> JSONResponse:  # type: ignore[no-untyped-def]
    """
    tags:
      - Transcripts
    summary: Retrieve full transcript for a lecture
    parameters:
      - name: lecture_id
        in: path
        required: true
        schema:
          type: string
    responses:
      200:
        description: Full transcript with all content
      404:
        description: Transcript not found
    """
    route_params = request.scope.get("path_params", {})
    lecture_id = route_params.get("lecture_id")

    if not lecture_id:
        return JSONResponse(
            {"error": "lecture_id is required"},
            status_code=400,
        )

    session_gen = get_session()
    session: AsyncSession = await session_gen.__anext__()

    try:
        transcript = await session.get(Transcript, lecture_id)

        if not transcript:
            return JSONResponse(
                {"error": "Transcript not found"},
                status_code=404,
            )

        return JSONResponse(
            {
                "lecture_id": transcript.lecture_id,
                "title": transcript.title,
                "collection_id": transcript.collection_id,
                "full_text": transcript.full_text,
                "segments": transcript.segments,
                "created_at": transcript.created_at.isoformat(),
                "updated_at": transcript.updated_at.isoformat(),
            },
        )
    finally:
        await session.close()


async def get_transcript_details(request) -> JSONResponse:  # type: ignore[no-untyped-def]
    """
    tags:
      - Transcripts
    summary: Get transcript details (metadata only, excluding fulltext and segments)
    parameters:
      - name: lecture_id
        in: path
        required: true
        schema:
          type: string
    responses:
      200:
        description: Transcript details
      404:
        description: Transcript not found
    """
    route_params = request.scope.get("path_params", {})
    lecture_id = route_params.get("lecture_id")

    if not lecture_id:
        return JSONResponse(
            {"error": "lecture_id is required"},
            status_code=400,
        )

    session_gen = get_session()
    session: AsyncSession = await session_gen.__anext__()

    try:
        transcript = await session.get(Transcript, lecture_id)

        if not transcript:
            return JSONResponse(
                {"error": "Transcript not found"},
                status_code=404,
            )

        return JSONResponse(
            {
                "lecture_id": transcript.lecture_id,
                "title": transcript.title,
                "collection_id": transcript.collection_id,
                "created_at": transcript.created_at.isoformat(),
                "updated_at": transcript.updated_at.isoformat(),
            },
        )
    finally:
        await session.close()


async def get_transcript_segments(request) -> JSONResponse:  # type: ignore[no-untyped-def]
    """
    tags:
      - Transcripts
    summary: Get transcript segments only
    parameters:
      - name: lecture_id
        in: path
        required: true
        schema:
          type: string
    responses:
      200:
        description: Transcript segments
      404:
        description: Transcript not found
    """
    route_params = request.scope.get("path_params", {})
    lecture_id = route_params.get("lecture_id")

    if not lecture_id:
        return JSONResponse(
            {"error": "lecture_id is required"},
            status_code=400,
        )

    session_gen = get_session()
    session: AsyncSession = await session_gen.__anext__()

    try:
        transcript = await session.get(Transcript, lecture_id)

        if not transcript:
            return JSONResponse(
                {"error": "Transcript not found"},
                status_code=404,
            )

        return JSONResponse(
            {
                "lecture_id": transcript.lecture_id,
                "segments": transcript.segments,
            },
        )
    finally:
        await session.close()


async def get_transcript_fulltext(request) -> JSONResponse:  # type: ignore[no-untyped-def]
    """
    tags:
      - Transcripts
    summary: Get transcript fulltext only
    parameters:
      - name: lecture_id
        in: path
        required: true
        schema:
          type: string
    responses:
      200:
        description: Transcript fulltext
      404:
        description: Transcript not found
    """
    route_params = request.scope.get("path_params", {})
    lecture_id = route_params.get("lecture_id")

    if not lecture_id:
        return JSONResponse(
            {"error": "lecture_id is required"},
            status_code=400,
        )

    session_gen = get_session()
    session: AsyncSession = await session_gen.__anext__()

    try:
        transcript = await session.get(Transcript, lecture_id)

        if not transcript:
            return JSONResponse(
                {"error": "Transcript not found"},
                status_code=404,
            )

        return JSONResponse(
            {
                "lecture_id": transcript.lecture_id,
                "full_text": transcript.full_text,
            },
        )
    finally:
        await session.close()


async def update_transcript_labels(request) -> JSONResponse:  # type: ignore[no-untyped-def]
    """
    tags:
      - Transcripts
    summary: Update transcript labels (title and collection)
    parameters:
      - name: lecture_id
        in: path
        required: true
        schema:
          type: string
    requestBody:
      required: true
      content:
        application/json:
          schema:
            type: object
            properties:
              title:
                type: string
                nullable: true
              collection_id:
                type: string
                nullable: true
    responses:
      200:
        description: Transcript labels updated
      400:
        description: Invalid request
      404:
        description: Transcript not found
    """
    route_params = request.scope.get("path_params", {})
    lecture_id = route_params.get("lecture_id")

    if not lecture_id:
        return JSONResponse(
            {"error": "lecture_id is required"},
            status_code=400,
        )

    session_gen = get_session()
    session: AsyncSession = await session_gen.__anext__()

    try:
        transcript = await session.get(Transcript, lecture_id)

        if not transcript:
            return JSONResponse(
                {"error": "Transcript not found"},
                status_code=404,
            )

        body = await request.json()
        update_data = TranscriptUpdateLabelsSchema(**body)

        if update_data.title is not None:
            transcript.title = update_data.title
        if update_data.collection_id is not None:
            transcript.collection_id = update_data.collection_id

        session.add(transcript)
        await session.commit()
        await session.refresh(transcript)

        return JSONResponse(
            {
                "lecture_id": transcript.lecture_id,
                "title": transcript.title,
                "collection_id": transcript.collection_id,
                "updated_at": transcript.updated_at.isoformat(),
            },
        )
    finally:
        await session.close()


async def update_transcript_segment(request) -> JSONResponse:  # type: ignore[no-untyped-def]
    """
    tags:
      - Transcripts
    summary: Update a specific segment in a transcript
    parameters:
      - name: lecture_id
        in: path
        required: true
        schema:
          type: string
    requestBody:
      required: true
      content:
        application/json:
          schema:
            type: object
            properties:
              segment_index:
                type: integer
                description: Index of the segment to update (0-based)
              new_text:
                type: string
                description: New text for the segment
            required:
              - segment_index
              - new_text
    responses:
      200:
        description: Segment updated successfully
      400:
        description: Invalid request or segment index out of range
      404:
        description: Transcript not found
    """
    route_params = request.scope.get("path_params", {})
    lecture_id = route_params.get("lecture_id")

    if not lecture_id:
        return JSONResponse(
            {"error": "lecture_id is required"},
            status_code=400,
        )

    session_gen = get_session()
    session: AsyncSession = await session_gen.__anext__()

    try:
        transcript = await session.get(Transcript, lecture_id)

        if not transcript:
            return JSONResponse(
                {"error": "Transcript not found"},
                status_code=404,
            )

        body = await request.json()
        update_data = TranscriptSegmentUpdateSchema(**body)

        if update_data.segment_index < 0 or update_data.segment_index >= len(
            transcript.segments
        ):
            return JSONResponse(
                {
                    "error": f"Segment index {update_data.segment_index} out of range (0-{len(transcript.segments) - 1})"
                },
                status_code=400,
            )

        # Update the segment text
        transcript.segments[update_data.segment_index]["text"] = update_data.new_text

        # Rebuild full_text from segments
        transcript.full_text = " ".join(
            [seg["text"] for seg in transcript.segments if seg.get("text")]
        )

        session.add(transcript)
        await session.commit()
        await session.refresh(transcript)

        return JSONResponse(
            {
                "lecture_id": transcript.lecture_id,
                "segment_index": update_data.segment_index,
                "updated_segment": transcript.segments[update_data.segment_index],
                "updated_at": transcript.updated_at.isoformat(),
            },
        )
    finally:
        await session.close()


routes = [
    Route(
        "/lectures/{lecture_id}/transcript",
        create_transcript,
        methods=["POST"],
    ),
    Route(
        "/lectures/{lecture_id}/transcript",
        get_transcript,
        methods=["GET"],
    ),
    Route(
        "/lectures/{lecture_id}/transcript/details",
        get_transcript_details,
        methods=["GET"],
    ),
    Route(
        "/lectures/{lecture_id}/transcript/segments",
        get_transcript_segments,
        methods=["GET"],
    ),
    Route(
        "/lectures/{lecture_id}/transcript/fulltext",
        get_transcript_fulltext,
        methods=["GET"],
    ),
    Route(
        "/lectures/{lecture_id}/transcript/labels",
        update_transcript_labels,
        methods=["PUT"],
    ),
    Route(
        "/lectures/{lecture_id}/transcript/segments",
        update_transcript_segment,
        methods=["PUT"],
    ),
]
