"""Project and Task Manager endpoints."""

from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..db import ProjectRecord, ProjectTaskRecord, get_db
from ..schemas import ProjectCreate, ProjectOut, TaskCreate, TaskOut, TaskUpdate
from .deps import verify_api_token

router = APIRouter(prefix="/api/v1/projects", tags=["projects"], dependencies=[Depends(verify_api_token)])


def _task_to_out(t: ProjectTaskRecord) -> TaskOut:
    return TaskOut(
        id=t.id,
        project_id=t.project_id,
        title=t.title,
        notes=t.notes,
        completed=t.completed,
        priority=t.priority,
        due_at=t.due_at,
        reminder_enabled=t.reminder_enabled,
        created_at=t.created_at,
    )


async def _project_to_out(db: AsyncSession, p: ProjectRecord) -> ProjectOut:
    tasks = (
        await db.execute(
            select(ProjectTaskRecord)
            .where(ProjectTaskRecord.project_id == p.id)
            .order_by(ProjectTaskRecord.completed.asc(), ProjectTaskRecord.created_at.asc())
        )
    ).scalars().all()
    return ProjectOut(
        id=p.id,
        name=p.name,
        description=p.description,
        status=p.status,
        priority=p.priority,
        tasks=[_task_to_out(t) for t in tasks],
        created_at=p.created_at,
        updated_at=p.updated_at,
    )


@router.post("", response_model=ProjectOut, status_code=201)
async def create_project_endpoint(
    payload: ProjectCreate,
    db: AsyncSession = Depends(get_db),
) -> ProjectOut:
    proj = ProjectRecord(
        name=payload.name.strip(),
        description=payload.description.strip(),
        priority=payload.priority,
    )
    db.add(proj)
    await db.commit()
    await db.refresh(proj)
    return await _project_to_out(db, proj)


@router.get("", response_model=List[ProjectOut])
async def list_projects_endpoint(db: AsyncSession = Depends(get_db)) -> List[ProjectOut]:
    rows = (
        await db.execute(select(ProjectRecord).order_by(ProjectRecord.updated_at.desc()))
    ).scalars().all()
    return [await _project_to_out(db, p) for p in rows]


@router.post("/{project_id}/tasks", response_model=TaskOut, status_code=201)
async def create_task_endpoint(
    project_id: str,
    payload: TaskCreate,
    db: AsyncSession = Depends(get_db),
) -> TaskOut:
    proj = (await db.execute(select(ProjectRecord).where(ProjectRecord.id == project_id))).scalar_one_or_none()
    if proj is None:
        raise HTTPException(status_code=404, detail="Project not found")
    task = ProjectTaskRecord(
        project_id=project_id,
        title=payload.title.strip(),
        notes=payload.notes.strip(),
        priority=payload.priority,
        due_at=payload.due_at,
        reminder_enabled=payload.reminder_enabled,
    )
    db.add(task)
    await db.commit()
    await db.refresh(task)
    return _task_to_out(task)


@router.patch("/tasks/{task_id}", response_model=TaskOut)
async def update_task_endpoint(
    task_id: str,
    payload: TaskUpdate,
    db: AsyncSession = Depends(get_db),
) -> TaskOut:
    task = (
        await db.execute(select(ProjectTaskRecord).where(ProjectTaskRecord.id == task_id))
    ).scalar_one_or_none()
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    if payload.title is not None:
        task.title = payload.title.strip()
    if payload.notes is not None:
        task.notes = payload.notes.strip()
    if payload.completed is not None:
        task.completed = payload.completed
    if payload.priority is not None:
        task.priority = payload.priority
    if payload.reminder_enabled is not None:
        task.reminder_enabled = payload.reminder_enabled
    await db.commit()
    await db.refresh(task)
    return _task_to_out(task)


@router.delete("/{project_id}")
async def delete_project_endpoint(project_id: str, db: AsyncSession = Depends(get_db)) -> dict:
    proj = (await db.execute(select(ProjectRecord).where(ProjectRecord.id == project_id))).scalar_one_or_none()
    if proj is None:
        raise HTTPException(status_code=404, detail="Project not found")
    await db.delete(proj)
    await db.commit()
    return {"deleted": True, "id": project_id}
