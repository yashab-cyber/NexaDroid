"""Personal Memory Center & Knowledge Graph endpoints."""

from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy.ext.asyncio import AsyncSession

from ..db import get_db
from ..schemas import (
    KnowledgeGraphOut,
    MemoryCreate,
    MemoryOut,
    MemorySearchRequest,
    MemorySearchResult,
    MemoryUpdate,
)
from ..services import memory_service
from ..services.ws_hub import ws_hub
from .deps import verify_api_token

router = APIRouter(prefix="/api/v1/memories", tags=["memories"], dependencies=[Depends(verify_api_token)])


@router.post("", response_model=MemoryOut, status_code=201)
async def create_memory_endpoint(
    payload: MemoryCreate,
    db: AsyncSession = Depends(get_db),
) -> MemoryOut:
    mem = await memory_service.create_memory(db, payload)
    await ws_hub.broadcast("memory_created", {"id": mem.id, "title": mem.title, "layer": mem.layer})
    return mem


@router.get("", response_model=List[MemoryOut])
async def list_memories_endpoint(
    layer: Optional[str] = None,
    category: Optional[str] = None,
    limit: int = 100,
    db: AsyncSession = Depends(get_db),
) -> List[MemoryOut]:
    return await memory_service.list_memories(db, layer=layer, category=category, limit=limit)


@router.post("/search", response_model=List[MemorySearchResult])
async def search_memories_endpoint(
    payload: MemorySearchRequest,
    db: AsyncSession = Depends(get_db),
) -> List[MemorySearchResult]:
    return await memory_service.semantic_search_memories(
        db,
        query=payload.query,
        layer=payload.layer,
        limit=payload.limit,
        include_graph_neighbors=payload.include_graph_neighbors,
    )


@router.get("/graph", response_model=KnowledgeGraphOut)
async def knowledge_graph_endpoint(db: AsyncSession = Depends(get_db)) -> KnowledgeGraphOut:
    return await memory_service.get_knowledge_graph(db)


@router.get("/export")
async def export_memories_endpoint(
    format: str = "json",
    db: AsyncSession = Depends(get_db),
):
    if format.lower() == "markdown":
        md = await memory_service.export_memories_markdown(db)
        return Response(content=md, media_type="text/markdown")
    memories = await memory_service.list_memories(db, limit=1000)
    return {"count": len(memories), "memories": [m.model_dump(mode="json") for m in memories]}


@router.patch("/{memory_id}", response_model=MemoryOut)
async def update_memory_endpoint(
    memory_id: str,
    payload: MemoryUpdate,
    db: AsyncSession = Depends(get_db),
) -> MemoryOut:
    updated = await memory_service.update_memory(db, memory_id, payload)
    if updated is None:
        raise HTTPException(status_code=404, detail="Memory not found")
    return updated


@router.delete("/{memory_id}")
async def delete_memory_endpoint(
    memory_id: str,
    db: AsyncSession = Depends(get_db),
) -> dict:
    ok = await memory_service.delete_memory(db, memory_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Memory not found")
    return {"deleted": True, "id": memory_id}
