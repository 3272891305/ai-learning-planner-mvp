from pydantic import BaseModel
from typing import List, Optional


class RepositoryBrief(BaseModel):
    id: int
    name: str
    description: Optional[str] = None
    language: Optional[str] = None
    stars: Optional[int] = None
    updatedAt: Optional[str] = None
    githubUrl: Optional[str] = None


class LearningPathRequest(BaseModel):
    repositories: List[RepositoryBrief]


class Stage(BaseModel):
    name: str
    description: str
    repositories: List[str]


class LearningPathResponse(BaseModel):
    title: str
    stages: List[Stage]
