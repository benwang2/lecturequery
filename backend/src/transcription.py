"""Transcription worker using faster-whisper."""

import asyncio
import os

from faster_whisper import WhisperModel
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import NullPool
from sqlmodel import select, update

from src.database import DATABASE_URL
from src.models import Transcript, TranscriptionJob


async def transcribe_audio_file(job_id: int) -> None:
    """Transcribe an audio file using faster-whisper.

    Args:
        job_id: The TranscriptionJob ID to process.
    """
    # Create a new engine for this task (runs in different thread context)
    engine = create_async_engine(
        DATABASE_URL,
        echo=False,
        future=True,
        poolclass=NullPool,
    )

    async_session_maker = sessionmaker(
        engine,
        class_=AsyncSession,
        expire_on_commit=False,
        future=True,
    )
    async_session = async_session_maker()

    try:
        async with async_session:
            # Fetch the job
            stmt = select(TranscriptionJob).where(TranscriptionJob.id == job_id)
            result = await async_session.execute(stmt)
            job = result.scalars().first()

            if not job:
                print(f"Job {job_id} not found")
                return

            # Update status to processing
            await async_session.execute(
                update(TranscriptionJob)
                .where(TranscriptionJob.id == job_id)
                .values(status="processing")
            )
            await async_session.commit()

            # Run transcription in thread pool to avoid blocking
            loop = asyncio.get_event_loop()
            segments, info = await loop.run_in_executor(
                None, _transcribe_sync, job.file_path
            )

            # Build full text from segments
            full_text = " ".join([segment.text for segment in segments])

            # Create transcript record
            transcript = Transcript(
                lecture_id=job.lecture_id,
                full_text=full_text,
                segments=[
                    {
                        "start": segment.start,
                        "end": segment.end,
                        "text": segment.text,
                    }
                    for segment in segments
                ],
            )
            async_session.add(transcript)

            # Update job status to completed
            await async_session.execute(
                update(TranscriptionJob)
                .where(TranscriptionJob.id == job_id)
                .values(status="completed")
            )
            await async_session.commit()

            print(f"Job {job_id} completed successfully")

    except Exception as e:
        # Update job status to failed with error message
        error_msg = str(e)
        async with async_session:
            await async_session.execute(
                update(TranscriptionJob)
                .where(TranscriptionJob.id == job_id)
                .values(status="failed", error_message=error_msg)
            )
            await async_session.commit()
        print(f"Job {job_id} failed: {error_msg}")
    finally:
        await engine.dispose()


def _transcribe_sync(file_path: str) -> tuple:  # type: ignore[type-arg]
    """Synchronous transcription function (runs in thread pool).

    Args:
        file_path: Path to the audio file.

    Returns:
        Tuple of (segments, info) from whisper.
    """
    model = WhisperModel("base", device="cpu", compute_type="int8")
    segments, info = model.transcribe(file_path)
    return list(segments), info


def cleanup_file(file_path: str) -> None:
    """Delete the uploaded file after transcription.

    Args:
        file_path: Path to the file to delete.
    """
    try:
        if os.path.exists(file_path):
            os.remove(file_path)
            print(f"Deleted file: {file_path}")
    except Exception as e:
        print(f"Error deleting file {file_path}: {e}")
