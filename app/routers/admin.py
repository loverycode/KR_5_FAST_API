from fastapi import APIRouter, Depends, HTTPException
from app.dependencies import require_admin, get_storage_dep
from app.storage import TaskStorage

router = APIRouter(prefix="/admin", tags=["admin"])

@router.get("/stats")
def get_admin_stats(admin: dict = Depends(require_admin), storage: TaskStorage = Depends(get_storage_dep)):
    all_tasks = storage.get_all_tasks()
    total_tasks = len(all_tasks)
    by_status = {"todo": 0, "in_progress": 0, "done": 0}
    for task in all_tasks:
        status = task["status"]
        if status in by_status:
            by_status[status] += 1
    return {"total_tasks": total_tasks, "by_status": by_status}

@router.delete("/tasks/{task_id}", status_code=204)
def admin_delete_task(task_id: int, admin: dict = Depends(require_admin), storage: TaskStorage = Depends(get_storage_dep)):
    if storage.get_by_id(task_id) is None:
        raise HTTPException(status_code=404, detail="Task not found")
    storage.delete(task_id)
