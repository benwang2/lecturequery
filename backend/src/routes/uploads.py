"""File upload and transcription routes."""

import asyncio
from datetime import datetime
from pathlib import Path

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import select
from starlette.responses import JSONResponse
from starlette.routing import Route

from src.database import get_session
from src.hash_utils import get_file_hash, get_file_size
from src.models import FileHash, TranscriptionJob
from src.transcription import transcribe_audio_file

UPLOADS_DIR = Path("./uploads")
ALLOWED_EXTENSIONS = {".mp3", ".mp4", ".wav", ".m4a", ".flac"}


def ensure_uploads_dir() -> None:
    """Ensure the uploads directory exists."""
    UPLOADS_DIR.mkdir(exist_ok=True)


async def upload_file(request) -> JSONResponse:  # type: ignore[no-untyped-def]
    """
    tags:
      - Uploads
    summary: Upload audio file for transcription
    requestBody:
      required: true
      content:
        multipart/form-data:
          schema:
            type: object
            properties:
              file:
                type: string
                format: binary
              lecture_id:
                type: integer
                description: Optional lecture ID to associate with transcription
    responses:
      202:
        description: File accepted for transcription
        content:
          application/json:
            schema:
              type: object
              properties:
                job_id:
                  type: integer
                status:
                  type: string
                message:
                  type: string
      400:
        description: Invalid file or request
      404:
        description: Lecture not found (if lecture_id provided)
    """
    try:
        form = await request.form()
        file = form.get("file")

        if not file:
            return JSONResponse(
                {"error": "No file provided"},
                status_code=400,
            )

        filename = file.filename
        if not filename:
            return JSONResponse(
                {"error": "Invalid filename"},
                status_code=400,
            )

        # Validate file extension
        file_ext = Path(filename).suffix.lower()
        if file_ext not in ALLOWED_EXTENSIONS:
            return JSONResponse(
                {
                    "error": f"File type not supported. Allowed types: {', '.join(ALLOWED_EXTENSIONS)}"
                },
                status_code=400,
            )

        # Save file to disk
        ensure_uploads_dir()
        timestamp = datetime.utcnow().timestamp()
        safe_filename = f"{timestamp}_{filename}"
        file_path = UPLOADS_DIR / safe_filename

        contents = await file.read()
        with open(file_path, "wb") as f:
            f.write(contents)

        # Compute file hash for deduplication (in executor to avoid blocking)
        loop = asyncio.get_event_loop()
        file_hash = await loop.run_in_executor(None, get_file_hash, str(file_path))
        file_size = get_file_size(file_path)

        # Create transcription job in database
        session_gen = get_session()
        session: AsyncSession = await session_gen.__anext__()

        try:
            # Parse lecture_id if provided
            lecture_id_str = form.get("lecture_id")
            lecture_id: str | None = None
            if lecture_id_str:
                lecture_id = str(lecture_id_str)

            # Check if file hash already exists
            existing_hash = await session.execute(
                select(FileHash).where(FileHash.file_hash == file_hash)
            )
            hash_record = existing_hash.scalar_one_or_none()

            if hash_record:
                # File is a duplicate
                # Clean up the uploaded file since it's a duplicate
                try:
                    Path(file_path).unlink()
                except Exception:
                    pass

                return JSONResponse(
                    {
                        "duplicate": True,
                        "original_lecture_id": hash_record.lecture_id,
                        "message": "File is a duplicate. Use the existing transcript.",
                    },
                    status_code=409,
                )

            # File is unique - create transcription job
            job = TranscriptionJob(
                lecture_id=lecture_id,
                file_path=str(file_path),
                original_filename=filename,
                status="pending",
            )
            session.add(job)
            await session.commit()
            await session.refresh(job)

            # Store file hash for future deduplication
            file_hash_record = FileHash(
                file_hash=file_hash,
                file_size=file_size,
                original_filename=filename,
                lecture_id=lecture_id,
            )
            session.add(file_hash_record)
            await session.commit()
            # Get scheduler from app state
            scheduler: AsyncIOScheduler | None = request.app.state.scheduler
            if scheduler and scheduler.running:
                # Schedule transcription job
                scheduler.add_job(
                    transcribe_audio_file,
                    args=(job.id,),
                    id=f"transcribe_{job.id}",
                    replace_existing=True,
                )

            return JSONResponse(
                {
                    "job_id": job.id,
                    "status": job.status,
                    "message": "File uploaded and scheduled for transcription",
                },
                status_code=202,
            )
        finally:
            await session.close()

    except Exception as e:
        return JSONResponse(
            {"error": str(e)},
            status_code=500,
        )


async def get_job_status(request) -> JSONResponse:  # type: ignore[no-untyped-def]
    """
    tags:
      - Uploads
    summary: Get status of a transcription job
    parameters:
      - name: job_id
        in: path
        required: true
        schema:
          type: string
    responses:
      200:
        description: Job status
        content:
          application/json:
            schema:
              type: object
              properties:
                job_id:
                  type: string
                status:
                  type: string
                  enum: [pending, processing, completed, failed]
                error_message:
                  type: string
                  nullable: true
      404:
        description: Job not found
    """
    try:
        job_id = request.path_params.get("job_id")

        session_gen = get_session()
        session: AsyncSession = await session_gen.__anext__()

        try:
            job = await session.get(TranscriptionJob, job_id)

            if not job:
                return JSONResponse(
                    {"error": "Job not found"},
                    status_code=404,
                )

            return JSONResponse(
                {
                    "job_id": job.id,
                    "status": job.status,
                    "error_message": job.error_message,
                },
                status_code=200,
            )
        finally:
            await session.close()

    except Exception as e:
        return JSONResponse(
            {"error": str(e)},
            status_code=500,
        )


routes = [
    Route("/uploads", endpoint=upload_file, methods=["POST"]),
    Route("/uploads/{job_id}/status", endpoint=get_job_status, methods=["GET"]),
]
