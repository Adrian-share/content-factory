"""SQLModel 数据模型定义。"""
from datetime import datetime
from typing import Optional
from sqlmodel import Field, SQLModel


class Entry(SQLModel, table=True):
    """内容条目表。"""
    __tablename__ = "entries"

    id: str = Field(primary_key=True)
    title: str
    url: str
    description: Optional[str] = None
    language: Optional[str] = None
    stars: Optional[int] = None
    tags: str = "[]"  # JSON 数组
    source: str
    published_at: Optional[str] = None
    collected_at: str
    priority: int = Field(default=0)  # 0=未标记, 1=无用, 2=值得看, 3=收藏
    hash: Optional[str] = None


class Run(SQLModel, table=True):
    """采集运行记录表。"""
    __tablename__ = "runs"

    run_id: str = Field(primary_key=True)
    date: str
    status: str  # success/degraded/failed
    start_at: str
    end_at: Optional[str] = None
    entries_count: int = 0
    errors_count: int = 0


class FeedConfig(SQLModel, table=True):
    """Feed 配置表。"""
    __tablename__ = "feeds"

    id: str = Field(primary_key=True)
    feed_url: str
    schedule: str  # daily/weekly
    tags: str = "[]"  # JSON 数组
    enabled: int = 1
