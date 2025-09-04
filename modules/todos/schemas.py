from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

class TodoItemCreate(BaseModel):
    title: str
    description: Optional[str] = None
    due_at: Optional[datetime] = None

class TodoItemUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    due_at: Optional[datetime] = None
    completed: Optional[bool] = None

class TodoItemOut(BaseModel):
    id: int
    title: str
    description: Optional[str] = None
    due_at: Optional[datetime] = None
    completed: bool

    class Config:
        from_attributes = True

class TodoListCreate(BaseModel):
    name: str

class TodoListUpdate(BaseModel):
    name: Optional[str] = None

class TodoListOut(BaseModel):
    id: int
    name: str
    archived: bool
    items: List[TodoItemOut] = []

    class Config:
        from_attributes = True
