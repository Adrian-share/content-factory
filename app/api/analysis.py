"""AI 分析 API 接口。"""

from typing import Optional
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

    # 生成摘要
    summary_analyzer = SummaryAnalyzer(client)
    ai_summary = summary_analyzer.analyze(entry)

    # 生成标签
    tag_analyzer = TagAnalyzer(client)
    ai_tags = tag_analyzer.analyze(entry)

    # 生成分类
    ai_category = tag_analyzer.classify(entry)

    # 生成评分
    score_analyzer = ScoreAnalyzer(client)
    ai_score = score_analyzer.analyze(entry)

    # 更新 entry
    entry.ai_summary = ai_summary
    entry.ai_tags = ai_tags
    entry.ai_category = ai_category
    entry.ai_score = ai_score
    entry.ai_model_used = model
    entry.ai_processed_at = datetime.now(timezone.utc).isoformat()

    session.commit()
    session.refresh(entry)

    return ApiResponse(data=entry)
