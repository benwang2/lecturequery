"""Lecture routes."""

from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import select
from starlette.responses import JSONResponse
from starlette.routing import Route

from src.database import get_session
from src.models import Lecture, User
from src.schemas import LectureCreateSchema


async def create_lecture(request) -> JSONResponse:
    """
    tags:
      - Lectures
    summary: Create a new lecture
    security:
      - bearerAuth: []
    requestBody:
      required: true
      content:
        application/json:
          schema:
            type: object
            properties:
              title:
                type: string
              description:
                type: string
            required:
              - title
              - description
    responses:
      201:
        description: Lecture successfully created
        content:
          application/json:
            schema:
              type: object
              properties:
                id:
                  type: integer
                title:
                  type: string
                description:
                  type: string
      401:
        description: Unauthorized
      403:
        description: Admin access required
    """
    # Extract user from request context (set by auth middleware)
    user_id = request.scope.get("user_id")
    if not user_id:
        return JSONResponse({"error": "Unauthorized"}, status_code=401)

    session_gen = get_session()
    session: AsyncSession = await session_gen.__anext__()

    try:
        # Verify user is admin
        result = await session.execute(select(User).where(User.id == user_id))
        user = result.scalar_one_or_none()
        if not user or user.role != "admin":
            return JSONResponse(
                {"error": "Admin access required"},
                status_code=403,
            )

        body = await request.json()
        lecture_data = LectureCreateSchema(**body)

        lecture = Lecture(
            title=lecture_data.title,
            description=lecture_data.description,
            created_by=user_id,
        )
        session.add(lecture)
        await session.commit()
        await session.refresh(lecture)

        return JSONResponse(
            {
                "created_at": lecture.created_at.isoformat(),
                "created_by": lecture.created_by,
                "description": lecture.description,
                "id": lecture.id,
                "title": lecture.title,
            },
            status_code=201,
        )
    finally:
        await session.close()


async def get_lectures(request) -> JSONResponse:
    """
    tags:
      - Lectures
    summary: Retrieve all lectures
    security:
      - bearerAuth: []
    responses:
      200:
        description: List of all lectures
        content:
          application/json:
            schema:
              type: array
              items:
                type: object
                properties:
                  id:
                    type: integer
                  title:
                    type: string
                  description:
                    type: string
                  created_by:
                    type: integer
                  created_at:
                    type: string
                    format: date-time
      401:
        description: Unauthorized
    """
    session_gen = get_session()
    session: AsyncSession = await session_gen.__anext__()

    try:
        result = await session.execute(select(Lecture))
        lectures = result.scalars().all()

        return JSONResponse(
            [
                {
                    "created_at": lecture.created_at.isoformat(),
                    "created_by": lecture.created_by,
                    "description": lecture.description,
                    "id": lecture.id,
                    "title": lecture.title,
                }
                for lecture in lectures
            ],
        )
    finally:
        await session.close()


routes = [
    Route("/lectures", create_lecture, methods=["POST"]),
    Route("/lectures", get_lectures, methods=["GET"]),
]
