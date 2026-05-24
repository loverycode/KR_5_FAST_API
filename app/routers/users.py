from fastapi import APIRouter, Depends, HTTPException
from app.dependencies import get_current_user_with_role

router = APIRouter(prefix="/users", tags=["users"])

@router.get("/me")
def get_current_user_info(current_user: dict = Depends(get_current_user_with_role)):
    return current_user

@router.get("/{user_id}")
def get_user_by_id(user_id: int, current_user: dict = Depends(get_current_user_with_role)):
    if user_id != current_user["id"] and current_user["role"] != "admin":
        raise HTTPException(status_code=403, detail="Access denied")
    return {"id": user_id, "role": "user"}
