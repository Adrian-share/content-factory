"""API 响应模型。"""
from typing import Generic, TypeVar, Optional
from pydantic import BaseModel

T = TypeVar("T")


class ApiResponse(BaseModel, Generic[T]):
    data: T
    meta: dict = {}
    error: Optional[dict] = None


class EntryOut(BaseModel):
    id: str
    title: str
    url: str
    description: Optional[str]
    language: Optional[str]
    stars: Optional[int]
    tags: list[str]
    source: str
    published_at: Optional[str]
    collected_at: str
    priority: int


class PriorityUpdate(BaseModel):
    id: str
    priority: int


class StatsSummary(BaseModel):
    total_count: int
    by_priority: dict[str, int]
    by_source: dict[str, int]
