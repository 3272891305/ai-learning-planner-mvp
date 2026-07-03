import logging
from typing import Optional, Dict, Any

from sqlalchemy.orm import Session
from app.models.learning_path import UserProfileModel

logger = logging.getLogger("mvp")


def get_user_profile(db: Session, user_db_id: int) -> Optional[Dict[str, Any]]:
    record = (
        db.query(UserProfileModel)
        .filter(UserProfileModel.user_id == user_db_id)
        .first()
    )
    if not record:
        return None
    return {
        "skill_level": record.skill_level or "beginner",
        "learning_style": record.learning_style or "hands-on",
        "goals": record.goals or "",
        "preferred_hours_per_week": record.preferred_hours_per_week or 10,
    }


def save_user_profile(db: Session, user_db_id: int, profile: Dict[str, Any]) -> None:
    record = (
        db.query(UserProfileModel)
        .filter(UserProfileModel.user_id == user_db_id)
        .first()
    )
    if record:
        record.skill_level = profile.get("skill_level", "beginner")
        record.learning_style = profile.get("learning_style", "hands-on")
        record.goals = profile.get("goals", "")
        record.preferred_hours_per_week = profile.get("preferred_hours_per_week", 10)
    else:
        record = UserProfileModel(
            user_id=user_db_id,
            skill_level=profile.get("skill_level", "beginner"),
            learning_style=profile.get("learning_style", "hands-on"),
            goals=profile.get("goals", ""),
            preferred_hours_per_week=profile.get("preferred_hours_per_week", 10),
        )
        db.add(record)
    db.commit()
    logger.info("User profile saved", extra={"user_id": user_db_id})
