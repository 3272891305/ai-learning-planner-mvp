from fastapi import APIRouter
from app.schemas.response import success

router = APIRouter()


@router.get("/health")
async def health():
    return success(data={"status": "ok"})
