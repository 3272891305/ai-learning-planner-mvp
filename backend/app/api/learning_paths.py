from fastapi import APIRouter, HTTPException, Request, Depends
from sqlalchemy.orm import Session
from app.db.base import get_db
from app.schemas.response import success
from app.services.persistence_service import get_all_learning_paths, get_learning_path_by_id
from app.services.auth_service import get_user_id_by_uuid

router = APIRouter()


@router.get("/api/learning-paths")
async def list_learning_paths(request: Request, db: Session = Depends(get_db)):
    user_uuid = request.state.user_uuid
    if not user_uuid:
        return success(data=[])

    user_db_id = get_user_id_by_uuid(db, user_uuid)
    if not user_db_id:
        return success(data=[])

    paths = get_all_learning_paths(db, user_db_id)
    return success(data=paths)


@router.get("/api/learning-path/{path_id}")
async def get_learning_path(path_id: int, request: Request, db: Session = Depends(get_db)):
    user_uuid = request.state.user_uuid
    if not user_uuid:
        raise HTTPException(status_code=401, detail="\u672a\u8ba4\u8bc1")

    user_db_id = get_user_id_by_uuid(db, user_uuid)
    if not user_db_id:
        raise HTTPException(status_code=404, detail="\u5b66\u4e60\u8def\u7ebf\u4e0d\u5b58\u5728")

    lp = get_learning_path_by_id(db, path_id, user_id=user_db_id)
    if not lp:
        raise HTTPException(status_code=404, detail="\u5b66\u4e60\u8def\u7ebf\u4e0d\u5b58\u5728")

    return success(data=lp)
