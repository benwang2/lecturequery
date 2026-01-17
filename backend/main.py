"""Application factory and setup."""

from starlette.applications import Starlette
from starlette.responses import HTMLResponse
from starlette.routing import Route
from starlette.schemas import SchemaGenerator

from src.database import init_db
from src.middleware import AuthMiddleware
from src.routes import auth, lectures, transcripts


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

    # Combine all routes
    routes = auth.routes + lectures.routes + transcripts.routes

    # Add documentation routes
    routes.append(
        Route("/schema", endpoint=schemas.OpenAPIResponse, include_in_schema=False)
    )
    routes.append(Route("/docs", endpoint=swagger_ui, include_in_schema=False))

    app = Starlette(routes=routes)

    # Add middleware
    app.add_middleware(AuthMiddleware)

    # Add startup event
    @app.on_event("startup")
    async def startup_event() -> None:
        """Initialize database on startup."""
        await init_db()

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
