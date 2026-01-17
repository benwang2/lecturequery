"""Collection routes for managing lecture collections (courses)."""

from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import select
from starlette.responses import JSONResponse
from starlette.routing import Route

from src.database import get_session
from src.models import Collection
from src.schemas import CollectionCreateSchema


async def create_collection(request) -> JSONResponse:  # type: ignore[no-untyped-def]
    """
    tags:
      - Collections
    summary: Create a new collection (course)
    requestBody:
      required: true
      content:
        application/json:
          schema:
            type: object
            properties:
              name:
                type: string
              description:
                type: string
                nullable: true
            required:
              - name
    responses:
      201:
        description: Collection created successfully
        content:
          application/json:
            schema:
              type: object
              properties:
                id:
                  type: string
                name:
                  type: string
                description:
                  type: string
                  nullable: true
                created_at:
                  type: string
                  format: date-time
      400:
        description: Invalid request
    """
    session_gen = get_session()
    session: AsyncSession = await session_gen.__anext__()

    try:
        body = await request.json()
        collection_data = CollectionCreateSchema(**body)

        collection = Collection(
            name=collection_data.name,
            description=collection_data.description,
        )
        session.add(collection)
        await session.commit()
        await session.refresh(collection)

        return JSONResponse(
            {
                "id": collection.id,
                "name": collection.name,
                "description": collection.description,
                "created_at": collection.created_at.isoformat(),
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


async def get_collections(request) -> JSONResponse:  # type: ignore[no-untyped-def]
    """
    tags:
      - Collections
    summary: List all collections
    responses:
      200:
        description: List of collections
        content:
          application/json:
            schema:
              type: array
              items:
                type: object
                properties:
                  id:
                    type: string
                  name:
                    type: string
                  description:
                    type: string
                    nullable: true
                  created_at:
                    type: string
                    format: date-time
    """
    session_gen = get_session()
    session: AsyncSession = await session_gen.__anext__()

    try:
        result = await session.execute(select(Collection))
        collections = result.scalars().all()

        return JSONResponse(
            [
                {
                    "id": c.id,
                    "name": c.name,
                    "description": c.description,
                    "created_at": c.created_at.isoformat(),
                }
                for c in collections
            ],
        )
    finally:
        await session.close()


async def get_collection(request) -> JSONResponse:  # type: ignore[no-untyped-def]
    """
    tags:
      - Collections
    summary: Get a specific collection
    parameters:
      - name: collection_id
        in: path
        required: true
        schema:
          type: string
    responses:
      200:
        description: Collection details
      404:
        description: Collection not found
    """
    collection_id = request.path_params.get("collection_id")

    session_gen = get_session()
    session: AsyncSession = await session_gen.__anext__()

    try:
        collection = await session.get(Collection, collection_id)

        if not collection:
            return JSONResponse(
                {"error": "Collection not found"},
                status_code=404,
            )

        return JSONResponse(
            {
                "id": collection.id,
                "name": collection.name,
                "description": collection.description,
                "created_at": collection.created_at.isoformat(),
            },
            status_code=200,
        )
    finally:
        await session.close()


async def update_collection(request) -> JSONResponse:  # type: ignore[no-untyped-def]
    """
    tags:
      - Collections
    summary: Update a collection
    parameters:
      - name: collection_id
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
              name:
                type: string
              description:
                type: string
                nullable: true
    responses:
      200:
        description: Collection updated
      400:
        description: Invalid request
      404:
        description: Collection not found
    """
    collection_id = request.path_params.get("collection_id")

    session_gen = get_session()
    session: AsyncSession = await session_gen.__anext__()

    try:
        collection = await session.get(Collection, collection_id)

        if not collection:
            return JSONResponse(
                {"error": "Collection not found"},
                status_code=404,
            )

        body = await request.json()
        update_data = CollectionCreateSchema(**body)

        collection.name = update_data.name
        collection.description = update_data.description

        session.add(collection)
        await session.commit()
        await session.refresh(collection)

        return JSONResponse(
            {
                "id": collection.id,
                "name": collection.name,
                "description": collection.description,
                "created_at": collection.created_at.isoformat(),
            },
            status_code=200,
        )
    except Exception as e:
        return JSONResponse(
            {"error": str(e)},
            status_code=400,
        )
    finally:
        await session.close()


routes = [
    Route("/collections", create_collection, methods=["POST"]),
    Route("/collections", get_collections, methods=["GET"]),
    Route("/collections/{collection_id}", get_collection, methods=["GET"]),
    Route("/collections/{collection_id}", update_collection, methods=["PUT"]),
]
