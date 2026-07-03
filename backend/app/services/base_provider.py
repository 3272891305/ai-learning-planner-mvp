from abc import ABC, abstractmethod
from typing import List, Optional, Dict
from app.schemas.learning_path import RepositoryBrief, LearningPathResponse


class BaseProvider(ABC):
    @abstractmethod
    async def generate(self, repos: List[RepositoryBrief], user_profile: Optional[Dict] = None, db=None) -> LearningPathResponse:
        pass
