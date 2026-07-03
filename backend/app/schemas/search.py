from pydantic import BaseModel
from typing import List, Optional


class SearchRequest(BaseModel):
    keyword: str


class RepositoryItem(BaseModel):
    id: int
    name: str
    owner: str
    description: Optional[str] = None
    language: Optional[str] = None
    stars: int
    updatedAt: str
    githubUrl: str


class SearchResponse(BaseModel):
    total: int
    repositories: List[RepositoryItem]
