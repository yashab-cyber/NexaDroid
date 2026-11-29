"""Hybrid AI chat and conversation history endpoints."""

import json
from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..config import Settings, get_settings
from ..db import ChatMessageRecord, ConversationRecord, get_db
from ..schemas import ChatRequest, ChatResponse
from ..services.hybrid_router import process_chat
from ..services.ws_hub import ws_hub
from .deps import verify_api_token

router = APIRouter(prefix="/api/v1/chat", tags=["chat"], dependencies=[Depends(verify_api_token)])


@router.post("", response_model=ChatResponse)
async def chat_endpoint(
    payload: ChatRequest,
    db: AsyncSession = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> ChatResponse:
    response = await process_chat(db, payload, settings)
    await ws_hub.broadcast(
        "chat_completed",
        {
            "conversation_id": response.conversation_id,
            "model_used": response.model_used,
            "route_target": response.route_target,
            "tokens_used": response.tokens_used,
            "latency_ms": response.latency_ms,
        },
    )
    return response


@router.get("/conversations")
async def list_conversations(db: AsyncSession = Depends(get_db)) -> List[dict]:
    rows = (
        await db.execute(select(ConversationRecord).order_by(ConversationRecord.updated_at.desc()).limit(50))
    ).scalars().all()
    return [
        {
            "id": c.id,
            "title": c.title,
            "routing_mode": c.routing_mode,
            "created_at": c.created_at,
            "updated_at": c.updated_at,
        }
        for c in rows
    ]


@router.get("/conversations/{conversation_id}/messages")
async def get_conversation_messages(
    conversation_id: str,
    db: AsyncSession = Depends(get_db),
) -> List[dict]:
    conv = (
        await db.execute(select(ConversationRecord).where(ConversationRecord.id == conversation_id))
    ).scalar_one_or_none()
    if conv is None:
        raise HTTPException(status_code=404, detail="Conversation not found")

    msgs = (
        await db.execute(
            select(ChatMessageRecord)
            .where(ChatMessageRecord.conversation_id == conversation_id)
            .order_by(ChatMessageRecord.created_at.asc())
        )
    ).scalars().all()
    return [
        {
            "id": m.id,
            "role": m.role,
            "content": m.content,
            "model_used": m.model_used,
            "route_target": m.route_target,
            "memory_ids": json.loads(m.memory_ids_json or "[]"),
            "proposed_actions": json.loads(m.proposed_actions_json or "[]"),
            "latency_ms": m.latency_ms,
            "tokens_used": m.tokens_used,
            "created_at": m.created_at,
        }
        for m in msgs
    ]
