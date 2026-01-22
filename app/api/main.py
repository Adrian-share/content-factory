"""FastAPI 应用入口。"""
import json
from fastapi import FastAPI, Query, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlmodel import select, func
from app.database import init_db, get_session
from app.models import Entry
from app.api.schemas import ApiResponse, EntryOut, PriorityUpdate, StatsSummary
from app.api.analysis import router as analysis_router

app = FastAPI(title="Content Factory API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册分析路由
app.include_router(analysis_router, prefix="/api")


@app.on_event("startup")
def startup():
    init_db()


@app.get("/api/entries", response_model=ApiResponse[list[EntryOut]])
def list_entries(
    date: str | None = None,
    source: str | None = None,
    priority: int | None = None,
    limit: int = Query(default=100, le=500),
    offset: int = 0,
):
    with get_session() as session:
        stmt = select(Entry)
        if date:
            stmt = stmt.where(Entry.collected_at.startswith(date))
        if source:
            stmt = stmt.where(Entry.source == source)
        if priority is not None:
            stmt = stmt.where(Entry.priority == priority)
        stmt = stmt.order_by(Entry.collected_at.desc()).offset(offset).limit(limit)
        entries = session.exec(stmt).all()
        result = [
            EntryOut(**{**e.model_dump(), "tags": json.loads(e.tags), "ai_tags": json.loads(e.ai_tags)})
            for e in entries
        ]
        return ApiResponse(data=result, meta={"count": len(result)})


@app.get("/api/entries/{entry_id:path}", response_model=ApiResponse[EntryOut])
def get_entry(entry_id: str):
    with get_session() as session:
        entry = session.get(Entry, entry_id)
        if not entry:
            raise HTTPException(404, "Entry not found")
        return ApiResponse(
            data=EntryOut(**{**entry.model_dump(), "tags": json.loads(entry.tags), "ai_tags": json.loads(entry.ai_tags)})
        )


@app.patch("/api/entries/priority", response_model=ApiResponse[EntryOut])
def update_priority(body: PriorityUpdate):
    with get_session() as session:
        entry = session.get(Entry, body.id)
        if not entry:
            raise HTTPException(404, "Entry not found")
        entry.priority = body.priority
        session.add(entry)
        session.commit()
        session.refresh(entry)
        return ApiResponse(
            data=EntryOut(**{**entry.model_dump(), "tags": json.loads(entry.tags), "ai_tags": json.loads(entry.ai_tags)})
        )


@app.get("/api/stats/summary", response_model=ApiResponse[StatsSummary])
def get_stats():
    with get_session() as session:
        total = session.exec(select(func.count(Entry.id))).one()

        priority_counts = session.exec(
            select(Entry.priority, func.count(Entry.id)).group_by(Entry.priority)
        ).all()
        by_priority = {str(p): c for p, c in priority_counts}

        source_counts = session.exec(
            select(Entry.source, func.count(Entry.id)).group_by(Entry.source)
        ).all()
        by_source = {s: c for s, c in source_counts}

        return ApiResponse(
            data=StatsSummary(
                total_count=total,
                by_priority=by_priority,
                by_source=by_source,
            )
        )


@app.post("/api/collect", response_model=ApiResponse[dict])
def trigger_collect(feed_id: str | None = None):
    from app.pipeline import run_collection
    result = run_collection(feed_id=feed_id)
    return ApiResponse(data=result)
