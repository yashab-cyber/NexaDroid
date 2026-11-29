"""Automation validation and auditable action history endpoints."""

from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from ..db import get_db
from ..schemas import AutomationAuditOut, AutomationExecuteRequest
from ..services.automation_service import list_audit_logs, record_and_validate_automation
from ..services.ws_hub import ws_hub
from .deps import verify_api_token

router = APIRouter(prefix="/api/v1/automation", tags=["automation"], dependencies=[Depends(verify_api_token)])


@router.post("/execute", response_model=AutomationAuditOut)
async def execute_automation_endpoint(
    payload: AutomationExecuteRequest,
    db: AsyncSession = Depends(get_db),
) -> AutomationAuditOut:
    result = await record_and_validate_automation(db, payload)
    await ws_hub.broadcast(
        "automation_audit",
        {"id": result.id, "action_type": result.action_type, "status": result.status},
    )
    if result.status == "awaiting_confirmation":
        raise HTTPException(
            status_code=403,
            detail={
                "message": "Confirmation required before sensitive Android automation.",
                "audit_id": result.id,
                "risk_level": result.risk_level,
            },
        )
    return result


@router.get("/history", response_model=List[AutomationAuditOut])
async def automation_history_endpoint(
    limit: int = 100,
    db: AsyncSession = Depends(get_db),
) -> List[AutomationAuditOut]:
    return await list_audit_logs(db, limit=limit)
