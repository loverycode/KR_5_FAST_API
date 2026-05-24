from fastapi import APIRouter, Depends, HTTPException, Query
from typing import Optional
from app.schemas import TaskCreate, TaskResponse, TaskUpdateStatus
from app.dependencies import get_current_user, get_storage_dep
from app.storage import TaskStorage

router = APIRouter(prefix="/tasks", tags=["tasks"])

@router.post("/", response_model=TaskResponse, status_code=201)
def create_task(task: TaskCreate, owner_id: int = Depends(get_current_user), storage: TaskStorage = Depends(get_storage_dep)):
    return storage.create(task, owner_id)

@router.get("/", response_model=list[TaskResponse])
def get_tasks(
    status: Optional[str] = Query(None),
    min_priority: Optional[int] = Query(None, ge=1, le=5),
    owner_id: int = Depends(get_current_user),
    storage: TaskStorage = Depends(get_storage_dep)
):
    return storage.get_by_owner(owner_id, status, min_priority)

@router.get("/{task_id}", response_model=TaskResponse)
def get_task(task_id: int, owner_id: int = Depends(get_current_user), storage: TaskStorage = Depends(get_storage_dep)):
    task = storage.get_by_id(task_id)
    if task is None or task.owner_id != owner_id:
        raise HTTPException(status_code=404, detail="Task not found")
    return task

@router.patch("/{task_id}/status", response_model=TaskResponse)
def update_task_status(task_id: int, update: TaskUpdateStatus, owner_id: int = Depends(get_current_user), storage: TaskStorage = Depends(get_storage_dep)):
    task = storage.get_by_id(task_id)
    if task is None or task.owner_id != owner_id:
        raise HTTPException(status_code=404, detail="Task not found")
    return storage.update_status(task_id, update.status)

@router.delete("/{task_id}", status_code=204)
def delete_task(task_id: int, owner_id: int = Depends(get_current_user), storage: TaskStorage = Depends(get_storage_dep)):
    task = storage.get_by_id(task_id)
    if task is None or task.owner_id != owner_id:
        raise HTTPException(status_code=404, detail="Task not found")
    storage.delete(task_id)
