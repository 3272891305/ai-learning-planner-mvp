import logging
from typing import List, Optional
from sqlalchemy.orm import Session
from app.models.learning_path import LearningPathModel, StageModel, StageRepositoryModel

logger = logging.getLogger("mvp")


def save_learning_path(db: Session, title: str, stages_data: list, user_id: int) -> int:
    lp = LearningPathModel(title=title, status="generated", user_id=user_id)
    db.add(lp)
    db.flush()

    for idx, stage in enumerate(stages_data):
        sm = StageModel(
            learning_path_id=lp.id,
            name=stage["name"],
            description=stage["description"],
            order=idx,
        )
        db.add(sm)
        db.flush()

        for ridx, repo_name in enumerate(stage["repositories"]):
            sr = StageRepositoryModel(
                stage_id=sm.id,
                name=repo_name,
                order=ridx,
            )
            db.add(sr)

    db.commit()
    logger.info("Learning path saved", extra={"lp_id": lp.id, "title": title, "user_id": user_id})
    return lp.id


def get_all_learning_paths(db: Session, user_id: int) -> list:
    paths = (
        db.query(LearningPathModel)
        .filter(LearningPathModel.user_id == user_id)
        .order_by(LearningPathModel.created_at.desc())
        .all()
    )
    return [
        {
            "id": p.id,
            "title": p.title,
            "createdAt": p.created_at.isoformat() if p.created_at else None,
            "status": p.status,
        }
        for p in paths
    ]


def get_learning_path_by_id(db: Session, path_id: int, user_id: Optional[int] = None) -> Optional[dict]:
    query = db.query(LearningPathModel).filter(LearningPathModel.id == path_id)
    if user_id is not None:
        query = query.filter(LearningPathModel.user_id == user_id)
    lp = query.first()
    if not lp:
        return None

    stages = []
    for stage in lp.stages:
        stages.append({
            "name": stage.name,
            "description": stage.description,
            "repositories": [r.name for r in stage.repositories],
        })

    return {
        "title": lp.title,
        "stages": stages,
    }
