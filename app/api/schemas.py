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

    # AI 分析字段
    ai_summary: Optional[str] = None
    ai_tags: list[str] = []
    ai_score: Optional[float] = None
    ai_category: Optional[str] = None
    ai_analysis: Optional[str] = None
    ai_processed_at: Optional[str] = None
    ai_model_used: Optional[str] = None
    ai_cost: Optional[float] = None


class PriorityUpdate(BaseModel):
    id: str
    priority: int


class StatsSummary(BaseModel):
    total_count: int
    by_priority: dict[str, int]
    by_source: dict[str, int]


class BatchAnalyzeRequest(BaseModel):
    entry_ids: list[str]


class BatchAnalyzeResponse(BaseModel):
    processed: list[str]
    skipped: list[str]
