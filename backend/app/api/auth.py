import logging
from fastapi import APIRouter, Request, Depends
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from app.db.base import get_db
from app.schemas.response import success
from app.services.auth_service import create_anonymous_user
from app.core.jwt import create_token, decode_token

router = APIRouter()
logger = logging.getLogger("mvp")

HEADER_NAME = "X-User-Token"


@router.post("/auth/anonymous")
async def auth_anonymous(request: Request, db: Session = Depends(get_db)):
    existing_token = request.headers.get(HEADER_NAME)
    if existing_token:
        payload = decode_token(existing_token)
        if payload:
            user_uuid = payload.get("user_id")
            logger.info("Reusing existing identity", extra={"user_uuid": str(user_uuid)[:8]})
            return success(data={"userId": user_uuid, "isAnonymous": True, "token": existing_token})

    user_uuid, _ = create_anonymous_user(db)
    token = create_token(user_uuid)
    logger.info("New anonymous user", extra={"user_uuid": user_uuid[:8]})

    return JSONResponse(
        status_code=200,
        content=success(data={"userId": user_uuid, "isAnonymous": True, "token": token}).model_dump(),
    )
