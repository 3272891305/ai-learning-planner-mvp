from typing import List, Optional, Dict
from sqlalchemy.orm import Session
from app.schemas.learning_path import RepositoryBrief, LearningPathResponse
from app.services.base_provider import BaseProvider
from app.services.qwen_provider import QwenProvider
from app.services.user_profile_service import get_user_profile, save_user_profile

_provider: BaseProvider = QwenProvider()


async def generate_learning_path(repos: List[RepositoryBrief], user_db_id: int, db: Session) -> LearningPathResponse:
    profile = get_user_profile(db, user_db_id)
    if profile is None:
        profile = {
            "skill_level": "beginner",
            "learning_style": "hands-on",
            "goals": "",
            "preferred_hours_per_week": 10,
        }
        save_user_profile(db, user_db_id, profile)
    return await _provider.generate(repos, user_profile=profile, db=db)
