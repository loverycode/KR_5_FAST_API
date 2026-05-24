from typing import Dict, List, Optional
from app.schemas import TaskCreate, TaskResponse, TaskStatus

class TaskStorage:
    def __init__(self):
        self._tasks: Dict[int, dict] = {}
        self._counter = 1
    
    def create(self, task: TaskCreate, owner_id: int) -> TaskResponse:
        task_id = self._counter
        self._counter += 1
        task_data = task.model_dump()
        task_data["id"] = task_id
        task_data["owner_id"] = owner_id
        self._tasks[task_id] = task_data
        return TaskResponse(**task_data)
    
    def get_by_owner(self, owner_id: int, status: Optional[str] = None, min_priority: Optional[int] = None) -> List[TaskResponse]:
        tasks = []
        for task_data in self._tasks.values():
            if task_data["owner_id"] != owner_id:
                continue
            if status and task_data["status"] != status:
                continue
            if min_priority and task_data["priority"] < min_priority:
                continue
            tasks.append(TaskResponse(**task_data))
        return tasks
    
    def get_by_id(self, task_id: int) -> Optional[TaskResponse]:
        task_data = self._tasks.get(task_id)
        if task_data:
            return TaskResponse(**task_data)
        return None
    
    def update_status(self, task_id: int, status: TaskStatus) -> Optional[TaskResponse]:
        if task_id not in self._tasks:
            return None
        self._tasks[task_id]["status"] = status
        return TaskResponse(**self._tasks[task_id])
    
    def delete(self, task_id: int) -> bool:
        if task_id in self._tasks:
            del self._tasks[task_id]
            return True
        return False
    
    def clear(self):
        self._tasks.clear()
        self._counter = 1
    
    def get_all_tasks(self) -> List[dict]:
        """Возвращает ВСЕ задачи из хранилища (для администратора)"""
        return list(self._tasks.values())

_storage = TaskStorage()

def get_storage() -> TaskStorage:
    return _storage
