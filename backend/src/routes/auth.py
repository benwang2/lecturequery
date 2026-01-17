"""Authentication routes."""

from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import select
from starlette.responses import JSONResponse
from starlette.routing import Route

from src.auth import create_access_token, hash_password, verify_password
from src.database import get_session
from src.models import User
from src.schemas import UserCreateSchema, UserLoginSchema


async def register(request) -> JSONResponse:
    """
    tags:
      - Authentication
    summary: Register a new user account
    requestBody:
      required: true
      content:
        application/json:
          schema:
            type: object
            properties:
              username:
                type: string
              email:
                type: string
                format: email
              password:
                type: string
            required:
              - username
              - email
              - password
    responses:
      201:
        description: User successfully registered
        content:
          application/json:
            schema:
              type: object
              properties:
                access_token:
                  type: string
                token_type:
                  type: string
                user:
                  type: object
      409:
        description: Username already exists
    """
    body = await request.json()
    user_data = UserCreateSchema(**body)

    session_gen = get_session()
    session: AsyncSession = await session_gen.__anext__()

    try:
        # Check if user already exists
        result = await session.execute(
            select(User).where(User.username == user_data.username)
        )
        if result.scalar_one_or_none():
            return JSONResponse(
                {"error": "Username already exists"},
                status_code=409,
            )

        # Create new user
        user = User(
            username=user_data.username,
            email=user_data.email,
            hashed_password=hash_password(user_data.password),
        )
        session.add(user)
        await session.commit()
        await session.refresh(user)

        access_token = create_access_token({"sub": str(user.id)})

        return JSONResponse(
            {
                "access_token": access_token,
                "token_type": "bearer",
                "user": {
                    "id": user.id,
                    "username": user.username,
                    "email": user.email,
                    "role": user.role,
                },
            },
            status_code=201,
        )
    finally:
        await session.close()


async def login(request) -> JSONResponse:
    """
    tags:
      - Authentication
    summary: Authenticate user and obtain JWT token
    requestBody:
      required: true
      content:
        application/json:
          schema:
            type: object
            properties:
              username:
                type: string
              password:
                type: string
            required:
              - username
              - password
    responses:
      200:
        description: Successfully authenticated
        content:
          application/json:
            schema:
              type: object
              properties:
                access_token:
                  type: string
                token_type:
                  type: string
                user:
                  type: object
      401:
        description: Invalid username or password
    """
    body = await request.json()
    login_data = UserLoginSchema(**body)

    session_gen = get_session()
    session: AsyncSession = await session_gen.__anext__()

    try:
        result = await session.execute(
            select(User).where(User.username == login_data.username)
        )
        user = result.scalar_one_or_none()

        if not user or not verify_password(login_data.password, user.hashed_password):
            return JSONResponse(
                {"error": "Invalid username or password"},
                status_code=401,
            )

        access_token = create_access_token({"sub": str(user.id)})

        return JSONResponse(
            {
                "access_token": access_token,
                "token_type": "bearer",
            },
        )
    finally:
        await session.close()


routes = [
    Route("/auth/register", register, methods=["POST"]),
    Route("/auth/login", login, methods=["POST"]),
]
