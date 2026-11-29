"""Confirmation-gated Android automation validation & audit service."""

import json
from typing import Dict, List

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..db.models import AutomationAuditRecord
from ..schemas import AutomationAuditOut, AutomationExecuteRequest

ACTION_RISK_POLICY: Dict[str, str] = {
    "open_app": "low",
    "launch_website": "low",
    "copy_text": "low",
    "share_info": "medium",
    "create_reminder": "low",
    "open_settings": "medium",
    "manage_notifications": "high",
    "draft_message": "sensitive",
    "multi_step_workflow": "sensitive",
    "delete_local_data": "sensitive",
}

SENSITIVE_RISK_LEVELS = {"medium", "high", "sensitive"}


def classify_action_risk(action_type: str) -> str:
    return ACTION_RISK_POLICY.get(action_type, "sensitive")


async def record_and_validate_automation(
    db: AsyncSession,
    payload: AutomationExecuteRequest,
) -> AutomationAuditOut:
    risk = classify_action_risk(payload.action_type)
    if risk in SENSITIVE_RISK_LEVELS and not payload.confirmed_by_user:
        audit = AutomationAuditRecord(
            action_type=payload.action_type,
            target=payload.target,
            params_json=json.dumps(payload.params),
            risk_level=risk,
            confirmed_by_user=False,
            status="awaiting_confirmation",
            result_message="Blocked pending explicit user confirmation.",
        )
        db.add(audit)
        await db.commit()
        await db.refresh(audit)
        return _audit_to_out(audit)

    audit = AutomationAuditRecord(
        action_type=payload.action_type,
        target=payload.target,
        params_json=json.dumps(payload.params),
        risk_level=risk,
        confirmed_by_user=payload.confirmed_by_user,
        status="authorized",
        result_message=f"Action '{payload.action_type}' authorized for execution on target '{payload.target}'.",
    )
    db.add(audit)
    await db.commit()
    await db.refresh(audit)
    return _audit_to_out(audit)


async def list_audit_logs(db: AsyncSession, limit: int = 100) -> List[AutomationAuditOut]:
    rows = (
        await db.execute(
            select(AutomationAuditRecord).order_by(AutomationAuditRecord.created_at.desc()).limit(limit)
        )
    ).scalars().all()
    return [_audit_to_out(r) for r in rows]


def _audit_to_out(rec: AutomationAuditRecord) -> AutomationAuditOut:
    return AutomationAuditOut(
        id=rec.id,
        action_type=rec.action_type,
        target=rec.target,
        params=json.loads(rec.params_json or "{}"),
        risk_level=rec.risk_level,
        confirmed_by_user=rec.confirmed_by_user,
        status=rec.status,
        result_message=rec.result_message,
        created_at=rec.created_at,
    )
