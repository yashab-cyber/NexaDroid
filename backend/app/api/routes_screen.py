"""Consent-gated Screen Intelligence endpoints."""

import json
from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..db import ScreenAnalysisRecord, get_db
from ..schemas import ScreenAnalyzeRequest, ScreenAnalyzeResponse
from ..services.screen_service import analyze_screen
from ..services.ws_hub import ws_hub
from .deps import verify_api_token

router = APIRouter(prefix="/api/v1/screen", tags=["screen-intelligence"], dependencies=[Depends(verify_api_token)])


@router.post("/analyze", response_model=ScreenAnalyzeResponse)
async def analyze_screen_endpoint(
    payload: ScreenAnalyzeRequest,
    db: AsyncSession = Depends(get_db),
) -> ScreenAnalyzeResponse:
    try:
        result = await analyze_screen(db, payload)
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc
    await ws_hub.broadcast(
        "screen_analyzed",
        {"id": result.id, "app_label": result.app_label, "screen_type": result.screen_type},
    )
    return result


@router.get("/history")
async def screen_history_endpoint(
    limit: int = 30,
    db: AsyncSession = Depends(get_db),
) -> List[dict]:
    rows = (
        await db.execute(
            select(ScreenAnalysisRecord).order_by(ScreenAnalysisRecord.created_at.desc()).limit(limit)
        )
    ).scalars().all()
    return [
        {
            "id": r.id,
            "app_package": r.app_package,
            "app_label": r.app_label,
            "screen_type": r.screen_type,
            "summary": r.summary,
            "important_items": json.loads(r.important_items_json or "[]"),
            "saved_memory_id": r.saved_memory_id,
            "created_at": r.created_at,
        }
        for r in rows
    ]
