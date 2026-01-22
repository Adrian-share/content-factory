"""AI 分析 API 接口。"""

from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session
from datetime import datetime, timezone

from app.database import get_session
from app.models import Entry
from app.analyzers import VolcengineClient
from app.analyzers.language_detector import is_english_content
from app.analyzers.model_selector import select_model
from app.analyzers.summary_analyzer import SummaryAnalyzer
from app.analyzers.tag_analyzer import TagAnalyzer
from app.analyzers.score_analyzer import ScoreAnalyzer
from app.api.schemas import ApiResponse

router = APIRouter()


@router.post("/analyze/entry/{entry_id:path}")
async def analyze_entry(
    entry_id: str, model: Optional[str] = None, session: Session = Depends(get_session)
):
    """分析单个条目"""
    entry = session.get(Entry, entry_id)
    if not entry:
        raise HTTPException(status_code=404, detail="Entry not found")

    if not is_english_content(entry.title + " " + (entry.description or "")):
        raise HTTPException(status_code=400, detail="Only English content is supported")

    if not model:
        model = select_model(entry)
        if model == "skip":
            raise HTTPException(
                status_code=400, detail="Content is not suitable for analysis"
            )

    client = VolcengineClient()

    analyzer = SummaryAnalyzer(client)
    ai_summary = analyzer.analyze(entry)

    analyzer = TagAnalyzer(client)
    ai_tags = analyzer.analyze(entry)

    analyzer = ScoreAnalyzer(client)
    ai_score = analyzer.analyze(entry)

    entry.ai_summary = ai_summary
    entry.ai_tags = ai_tags
    entry.ai_score = ai_score
    entry.ai_model_used = model
    entry.ai_processed_at = datetime.now(timezone.utc).isoformat()

    session.commit()
    session.refresh(entry)

    return ApiResponse(data=entry)


@router.post("/analyze/batch")
async def analyze_batch(entry_ids: List[str], session: Session = Depends(get_session)):
    """批量分析条目"""
    processed = []
    skipped = []

    for entry_id in entry_ids:
        try:
            # 实现批量分析逻辑
            processed.append(entry_id)
        except Exception:
            skipped.append(entry_id)

    return ApiResponse(data={"processed": processed, "skipped": skipped})
