"""AI Model Manager & Usage Telemetry endpoints."""

import json
from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from ..db import ModelRegistryRecord, UsageTelemetryRecord, get_db
from ..schemas import ModelOut, ModelSwitchRequest, UsageSummaryOut
from .deps import verify_api_token

router = APIRouter(prefix="/api/v1/models", tags=["models"], dependencies=[Depends(verify_api_token)])


def _model_to_out(rec: ModelRegistryRecord) -> ModelOut:
    return ModelOut(
        id=rec.id,
        display_name=rec.display_name,
        provider=rec.provider,
        runtime_kind=rec.runtime_kind,
        parameter_size=rec.parameter_size,
        quantization=rec.quantization,
        size_mb=rec.size_mb,
        capabilities=json.loads(rec.capabilities_json or "[]"),
        download_url=rec.download_url,
        is_active=rec.is_active,
        is_downloaded=rec.is_downloaded,
    )


@router.get("", response_model=List[ModelOut])
async def list_models_endpoint(db: AsyncSession = Depends(get_db)) -> List[ModelOut]:
    rows = (
        await db.execute(select(ModelRegistryRecord).order_by(ModelRegistryRecord.runtime_kind, ModelRegistryRecord.display_name))
    ).scalars().all()
    return [_model_to_out(r) for r in rows]


@router.post("/switch", response_model=ModelOut)
async def switch_model_endpoint(
    payload: ModelSwitchRequest,
    db: AsyncSession = Depends(get_db),
) -> ModelOut:
    target = (
        await db.execute(select(ModelRegistryRecord).where(ModelRegistryRecord.id == payload.model_id))
    ).scalar_one_or_none()
    if target is None:
        raise HTTPException(status_code=404, detail="Model not found")

    same_kind = (
        await db.execute(
            select(ModelRegistryRecord).where(ModelRegistryRecord.runtime_kind == target.runtime_kind)
        )
    ).scalars().all()
    for m in same_kind:
        m.is_active = m.id == target.id

    await db.commit()
    await db.refresh(target)
    return _model_to_out(target)


@router.get("/usage", response_model=UsageSummaryOut)
async def usage_summary_endpoint(db: AsyncSession = Depends(get_db)) -> UsageSummaryOut:
    rows = (await db.execute(select(UsageTelemetryRecord))).scalars().all()
    total = len(rows)
    if total == 0:
        return UsageSummaryOut(
            total_requests=0,
            local_requests=0,
            cloud_requests=0,
            offline_fallbacks=0,
            total_prompt_tokens=0,
            total_completion_tokens=0,
            avg_latency_ms=0.0,
        )
    local_reqs = sum(1 for r in rows if r.route_target == "local")
    cloud_reqs = sum(1 for r in rows if r.route_target == "cloud")
    offline_fb = sum(1 for r in rows if r.offline_fallback)
    prompt_tok = sum(r.prompt_tokens for r in rows)
    comp_tok = sum(r.completion_tokens for r in rows)
    avg_lat = round(sum(r.latency_ms for r in rows) / total, 2)
    return UsageSummaryOut(
        total_requests=total,
        local_requests=local_reqs,
        cloud_requests=cloud_reqs,
        offline_fallbacks=offline_fb,
        total_prompt_tokens=prompt_tok,
        total_completion_tokens=comp_tok,
        avg_latency_ms=avg_lat,
    )
