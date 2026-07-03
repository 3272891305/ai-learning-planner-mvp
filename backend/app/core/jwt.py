import jwt
from datetime import datetime, timedelta, timezone
from typing import Optional
from app.core.config import settings

ALGORITHM = "HS256"
EXPIRATION_DAYS = 30
COOKIE_NAME = "mvp_token"


def create_token(user_uuid: str) -> str:
    """Create a JWT for the given user UUID."""
    payload = {
        "user_id": user_uuid,
        "anonymous": True,
        "exp": datetime.now(timezone.utc) + timedelta(days=EXPIRATION_DAYS),
    }
    return jwt.encode(payload, settings.JWT_SECRET, algorithm=ALGORITHM)


def decode_token(token: str) -> Optional[dict]:
    """Decode and validate a JWT. Returns payload or None."""
    try:
        payload = jwt.decode(token, settings.JWT_SECRET, algorithms=[ALGORITHM])
        return payload
    except jwt.PyJWTError:
        return None


def get_token_from_cookies(cookies: dict) -> Optional[str]:
    """Extract JWT from cookies dict."""
    return cookies.get(COOKIE_NAME)
