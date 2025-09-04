from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from core.database import get_db
from modules.auth.router import get_current_user
from modules.auth import models as auth_models
from modules.todos import models as todo_models

router = APIRouter(prefix="/admin", tags=["admin"])


def require_admin(user: auth_models.User):
    # Strict admin check: must be active and have is_admin=True
    if not getattr(user, "is_active", True):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Inactive user")
    if getattr(user, "is_admin", False) is True:
        return
    raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admin access required")


@router.get("/users", response_model=List[dict])
def list_users(db: Session = Depends(get_db), current_user: auth_models.User = Depends(get_current_user)):
    require_admin(current_user)
    users = db.query(auth_models.User).all()
    return [
        {"id": u.id, "email": u.email, "full_name": u.full_name, "is_active": u.is_active, "is_admin": u.is_admin}
        for u in users
    ]

@router.post("/users/{user_id}/deactivate")
def deactivate_user(user_id: int, db: Session = Depends(get_db), current_user: auth_models.User = Depends(get_current_user)):
    require_admin(current_user)
    user = db.get(auth_models.User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    user.is_active = False
    db.commit()
    return {"status": "ok"}

@router.get("/lists", response_model=List[dict])
def admin_lists(db: Session = Depends(get_db), current_user: auth_models.User = Depends(get_current_user)):
    require_admin(current_user)
    lists = db.query(todo_models.TodoList).all()
    return [
        {"id": l.id, "name": l.name, "archived": l.archived, "owner_id": l.owner_id}
        for l in lists
    ]

@router.get("/items", response_model=List[dict])
def admin_items(db: Session = Depends(get_db), current_user: auth_models.User = Depends(get_current_user)):
    require_admin(current_user)
    items = db.query(todo_models.TodoItem).all()
    return [
        {"id": i.id, "title": i.title, "completed": i.completed, "list_id": i.list_id}
        for i in items
    ]
