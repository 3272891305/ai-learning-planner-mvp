from fastapi import APIRouter, HTTPException, Request
from app.schemas.search import SearchRequest
from app.core.config import settings
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter_search = Limiter(key_func=get_remote_address)
from app.schemas.response import success
from app.services.search_service import search_repositories
import logging

router = APIRouter()
logger = logging.getLogger("mvp")


@router.post("/api/search")
@limiter_search.limit(settings.RATE_LIMIT_SEARCH)
async def search(body: SearchRequest, request: Request):
    keyword = body.keyword.strip()
    if not keyword:
        raise HTTPException(status_code=400, detail="请输入关键词")

    try:
        repos = await search_repositories(keyword)
    except RuntimeError as e:
        logger.warning("Search failed", extra={"keyword": keyword, "error": str(e)})
        raise HTTPException(status_code=502, detail=str(e))

    return success(data={
        "total": len(repos),
        "repositories": [r.model_dump() for r in repos],
    })
