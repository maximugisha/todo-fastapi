from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from core.database import get_db
from modules.auth.router import get_current_user
from modules.auth import models as auth_models
from . import models, schemas

router = APIRouter(prefix="/todos", tags=["todos"])

# Todo Lists
@router.post("/lists", response_model=schemas.TodoListOut)
def create_list(payload: schemas.TodoListCreate, db: Session = Depends(get_db), current_user: auth_models.User = Depends(get_current_user)):
    todo_list = models.TodoList(name=payload.name, owner_id=current_user.id)
    db.add(todo_list)
    db.commit()
    db.refresh(todo_list)
    return todo_list

@router.get("/lists", response_model=List[schemas.TodoListOut])
def list_lists(db: Session = Depends(get_db), current_user: auth_models.User = Depends(get_current_user)):
    lists = db.query(models.TodoList).filter(models.TodoList.owner_id == current_user.id, models.TodoList.archived == False).all()
    return lists

@router.patch("/lists/{list_id}", response_model=schemas.TodoListOut)
def update_list(list_id: int, payload: schemas.TodoListUpdate, db: Session = Depends(get_db), current_user: auth_models.User = Depends(get_current_user)):
    lst = db.query(models.TodoList).filter(models.TodoList.id == list_id, models.TodoList.owner_id == current_user.id).first()
    if not lst:
        raise HTTPException(status_code=404, detail="List not found")
    if payload.name is not None:
        lst.name = payload.name
    db.commit()
    db.refresh(lst)
    return lst

@router.delete("/lists/{list_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_list(list_id: int, db: Session = Depends(get_db), current_user: auth_models.User = Depends(get_current_user)):
    lst = db.query(models.TodoList).filter(models.TodoList.id == list_id, models.TodoList.owner_id == current_user.id).first()
    if not lst:
        raise HTTPException(status_code=404, detail="List not found")
    db.delete(lst)
    db.commit()
    return None

@router.post("/lists/{list_id}/archive", response_model=schemas.TodoListOut)
def archive_list(list_id: int, db: Session = Depends(get_db), current_user: auth_models.User = Depends(get_current_user)):
    lst = db.query(models.TodoList).filter(models.TodoList.id == list_id, models.TodoList.owner_id == current_user.id).first()
    if not lst:
        raise HTTPException(status_code=404, detail="List not found")
    lst.archived = True
    db.commit()
    db.refresh(lst)
    return lst

@router.post("/lists/{list_id}/unarchive", response_model=schemas.TodoListOut)
def unarchive_list(list_id: int, db: Session = Depends(get_db), current_user: auth_models.User = Depends(get_current_user)):
    lst = db.query(models.TodoList).filter(models.TodoList.id == list_id, models.TodoList.owner_id == current_user.id).first()
    if not lst:
        raise HTTPException(status_code=404, detail="List not found")
    lst.archived = False
    db.commit()
    db.refresh(lst)
    return lst

# Todo Items
@router.post("/lists/{list_id}/items", response_model=schemas.TodoItemOut)
def add_item(list_id: int, payload: schemas.TodoItemCreate, db: Session = Depends(get_db), current_user: auth_models.User = Depends(get_current_user)):
    lst = db.query(models.TodoList).filter(models.TodoList.id == list_id, models.TodoList.owner_id == current_user.id, models.TodoList.archived == False).first()
    if not lst:
        raise HTTPException(status_code=404, detail="List not found or archived")
    item = models.TodoItem(title=payload.title, description=payload.description, due_at=payload.due_at, list_id=lst.id)
    db.add(item)
    db.commit()
    db.refresh(item)
    return item

@router.get("/lists/{list_id}/items", response_model=List[schemas.TodoItemOut])
def get_items(list_id: int, db: Session = Depends(get_db), current_user: auth_models.User = Depends(get_current_user)):
    lst = db.query(models.TodoList).filter(models.TodoList.id == list_id, models.TodoList.owner_id == current_user.id).first()
    if not lst:
        raise HTTPException(status_code=404, detail="List not found")
    items = db.query(models.TodoItem).filter(models.TodoItem.list_id == lst.id).all()
    return items

@router.patch("/items/{item_id}", response_model=schemas.TodoItemOut)
def update_item(item_id: int, payload: schemas.TodoItemUpdate, db: Session = Depends(get_db), current_user: auth_models.User = Depends(get_current_user)):
    item = db.query(models.TodoItem).join(models.TodoList).filter(models.TodoItem.id == item_id, models.TodoList.owner_id == current_user.id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    if payload.title is not None:
        item.title = payload.title
    if payload.description is not None:
        item.description = payload.description
    if payload.due_at is not None:
        item.due_at = payload.due_at
    if payload.completed is not None:
        item.completed = payload.completed
    db.commit()
    db.refresh(item)
    return item

@router.delete("/items/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_item(item_id: int, db: Session = Depends(get_db), current_user: auth_models.User = Depends(get_current_user)):
    item = db.query(models.TodoItem).join(models.TodoList).filter(models.TodoItem.id == item_id, models.TodoList.owner_id == current_user.id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    db.delete(item)
    db.commit()
    return None

@router.post("/items/{item_id}/complete", response_model=schemas.TodoItemOut)
def complete_item(item_id: int, db: Session = Depends(get_db), current_user: auth_models.User = Depends(get_current_user)):
    item = db.query(models.TodoItem).join(models.TodoList).filter(models.TodoItem.id == item_id, models.TodoList.owner_id == current_user.id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    item.completed = True
    db.commit()
    db.refresh(item)
    return item
