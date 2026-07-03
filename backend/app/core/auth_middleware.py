import logging
from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from app.core.jwt import decode_token
from app.api.auth import HEADER_NAME

logger = logging.getLogger("mvp")


class AuthMiddleware(BaseHTTPMiddleware):
    """Extract user identity from X-User-Token header."""

    async def dispatch(self, request: Request, call_next):
        request.state.user_id = None
        request.state.user_uuid = None

        token = request.headers.get(HEADER_NAME)
        if token:
            payload = decode_token(token)
            if payload:
                request.state.user_uuid = payload.get("user_id")

        response = await call_next(request)
        return response
