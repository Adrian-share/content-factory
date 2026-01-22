"""数据库连接和操作。"""
import json
from pathlib import Path
from sqlmodel import SQLModel, Session, create_engine, select
from .models import Entry, Run, FeedConfig

DATABASE_PATH = Path(__file__).parent.parent / "data" / "content.db"
DATABASE_URL = f"sqlite:///{DATABASE_PATH}"

engine = create_engine(DATABASE_URL, echo=False)


def init_db():
    """初始化数据库表。"""
    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)
    SQLModel.metadata.create_all(engine)


def get_session() -> Session:
    return Session(engine)


def upsert_entry(session: Session, data: dict) -> Entry:
    """插入或更新条目，保留 priority。"""
    # Entry 模型的有效字段
    valid_fields = {"id", "title", "url", "description", "language", "stars", "tags", "source", "published_at", "collected_at", "priority", "hash",
                    "ai_summary", "ai_tags", "ai_score", "ai_category", "ai_analysis", "ai_processed_at", "ai_model_used", "ai_cost"}

    existing = session.get(Entry, data["id"])
    if existing:
        for k, v in data.items():
            if k not in valid_fields or k == "priority":
                continue
            setattr(existing, k, json.dumps(v) if k == "tags" else v)
        session.add(existing)
        return existing
    entry = Entry(
        id=data["id"],
        title=data["title"],
        url=data["url"],
        description=data.get("description"),
        language=data.get("language"),
        stars=data.get("stars"),
        tags=json.dumps(data.get("tags", [])),
        source=data["source"],
        published_at=data.get("published_at"),
        collected_at=data["collected_at"],
        hash=data.get("hash"),
    )
    session.add(entry)
    return entry
