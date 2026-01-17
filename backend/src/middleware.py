"""Authentication middleware."""

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse

from src.auth import decode_token


class AuthMiddleware(BaseHTTPMiddleware):
    """Middleware to extract and validate JWT tokens."""

    async def dispatch(self, request: Request, call_next):
        """Process request and extract user info from JWT token."""
        # Skip auth for public endpoints
        public_routes = ["/auth/login", "/auth/register", "/docs", "/schema"]
        if request.url.path in public_routes:
            return await call_next(request)

        # Extract token from Authorization header
        auth_header = request.headers.get("Authorization")
        if not auth_header or not auth_header.startswith("Bearer "):
            return JSONResponse(
                {"error": "Missing or invalid Authorization header"},
                status_code=401,
            )

        token = auth_header.split(" ")[1]
        payload = decode_token(token)

        if not payload:
            return JSONResponse(
                {"error": "Invalid or expired token"},
                status_code=401,
            )

        user_id = payload.get("sub")
        if not user_id:
            return JSONResponse(
                {"error": "Invalid token payload"},
                status_code=401,
            )

        # Add user_id to request scope
        request.scope["user_id"] = int(user_id)

        return await call_next(request)
