from fastapi import Header, HTTPException, Depends
from typing import Optional
from app.storage import get_storage, TaskStorage

def get_current_user(x_user_id: Optional[str] = Header(None, alias="X-User-Id")) -> int:
    if x_user_id is None:
        raise HTTPException(status_code=401, detail="X-User-Id header required")
    try:
        return int(x_user_id)
    except ValueError:
        raise HTTPException(status_code=401, detail="Invalid X-User-Id format")

def get_current_user_with_role(
    x_user_id: Optional[str] = Header(None, alias="X-User-Id"),
    x_user_role: Optional[str] = Header("user", alias="X-User-Role")
) -> dict:
    if x_user_id is None:
        raise HTTPException(status_code=401, detail="X-User-Id header required")
    try:
        return {"id": int(x_user_id), "role": x_user_role}
    except ValueError:
        raise HTTPException(status_code=401, detail="Invalid X-User-Id format")

def require_admin(current_user: dict = Depends(get_current_user_with_role)) -> dict:
    if current_user["role"] != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    return current_user

def get_storage_dep() -> TaskStorage:
    return get_storage()
