"""Application factory and setup."""

from starlette.applications import Starlette
from starlette.responses import HTMLResponse
from starlette.routing import Route
from starlette.schemas import SchemaGenerator

from src.database import init_db
from src.routes import collections, lectures, transcripts, uploads
from src.scheduler import create_scheduler, shutdown_scheduler, start_scheduler


def create_app() -> Starlette:
    """Create and configure the Starlette application."""
    # Schema configuration
    schemas = SchemaGenerator(
        {"openapi": "3.0.0", "info": {"title": "lecturequery API", "version": "0.1.0"}}
    )

    async def swagger_ui(request):  # type: ignore[no-untyped-def]
        """Serve Swagger UI."""
        return HTMLResponse(
            """
            <!DOCTYPE html>
            <html>
            <head>
                <title>lecturequery API Documentation</title>
                <meta charset="utf-8"/>
                <meta name="viewport" content="width=device-width, initial-scale=1">
                <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/swagger-ui-dist@3/swagger-ui.css">
                <style>
                    html {
                        box-sizing: border-box;
                        overflow: -moz-scrollbars-vertical;
                        overflow-y: scroll;
                    }
                    *, *:before, *:after {
                        box-sizing: inherit;
                    }
                    body {
                        margin: 0;
                        background: #fafafa;
                    }
                </style>
            </head>
            <body>
                <div id="swagger-ui"></div>
                <script src="https://cdn.jsdelivr.net/npm/swagger-ui-dist@3/swagger-ui-bundle.js"></script>
                <script src="https://cdn.jsdelivr.net/npm/swagger-ui-dist@3/swagger-ui-standalone-preset.js"></script>
                <script>
                    window.onload = function() {
                        window.ui = SwaggerUIBundle({
                            url: "/schema",
                            dom_id: '#swagger-ui',
                            deepLinking: true,
                            presets: [
                                SwaggerUIBundle.presets.apis,
                                SwaggerUIStandalonePreset
                            ],
                            plugins: [
                                SwaggerUIBundle.plugins.DownloadUrl
                            ],
                            layout: "StandaloneLayout"
                        })
                    }
                </script>
            </body>
            </html>
            """
        )

    # Combine all routes (no auth routes needed)
    routes = collections.routes + lectures.routes + transcripts.routes + uploads.routes

    # Add documentation routes
    routes.append(
        Route("/schema", endpoint=schemas.OpenAPIResponse, include_in_schema=False)
    )
    routes.append(Route("/docs", endpoint=swagger_ui, include_in_schema=False))

    app = Starlette(routes=routes)

    # Initialize scheduler
    scheduler = create_scheduler()
    app.state.scheduler = scheduler

    # Add startup event
    @app.on_event("startup")
    async def startup_event() -> None:
        """Initialize database and start scheduler on startup."""
        await init_db()
        await start_scheduler(scheduler)

    # Add shutdown event
    @app.on_event("shutdown")
    async def shutdown_event() -> None:
        """Shut down scheduler gracefully."""
        await shutdown_scheduler(scheduler)

    return app


app = create_app()


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
    )
