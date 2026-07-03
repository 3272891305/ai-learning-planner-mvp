from fastapi import APIRouter, HTTPException, Request, Depends
from sqlalchemy.orm import Session
from app.db.base import get_db
from app.schemas.learning_path import LearningPathRequest
from app.schemas.response import success
from app.services.learning_path_service import generate_learning_path
from app.services.persistence_service import save_learning_path
from app.services.auth_service import get_user_id_by_uuid
from app.core.config import settings
from slowapi import Limiter
from slowapi.util import get_remote_address
import logging

router = APIRouter()
logger = logging.getLogger("mvp")

limiter_lp = Limiter(key_func=get_remote_address)


@router.post("/api/learning-path")
@limiter_lp.limit(settings.RATE_LIMIT_LEARNING_PATH)
async def create_learning_path(body: LearningPathRequest, request: Request, db: Session = Depends(get_db)):
    if not body.repositories or len(body.repositories) < 2:
        raise HTTPException(status_code=400, detail="请至少选择两个项目")

    for repo in body.repositories:
        if repo.id is None:
            raise HTTPException(status_code=400, detail="仓库 ID 不能为空")

    user_uuid = request.state.user_uuid
    if not user_uuid:
        raise HTTPException(status_code=401, detail="未认证")

    user_db_id = get_user_id_by_uuid(db, user_uuid)
    if not user_db_id:
        raise HTTPException(status_code=401, detail="用户不存在")

    try:
        result = await generate_learning_path(body.repositories, user_db_id, db)
        stages_dict = [
            {
                "name": s.name,
                "description": s.description,
                "repositories": s.repositories,
            }
            for s in result.stages
        ]
        saved_id = save_learning_path(db, result.title, stages_dict, user_db_id)

        return success(data={
            "id": saved_id,
            "title": result.title,
            "stages": [s.model_dump() for s in result.stages],
        })
    except Exception:
        logger.exception("Learning path generation failed")
        raise HTTPException(status_code=500, detail="学习路线生成失败")
