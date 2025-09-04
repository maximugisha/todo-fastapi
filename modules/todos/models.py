from sqlalchemy import Column, Integer, String, DateTime, func, Boolean, ForeignKey, Text
from sqlalchemy.orm import relationship
from core.database import Base

class TodoList(Base):
    __tablename__ = "todo_lists"
    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    archived = Column(Boolean, default=False)
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    owner = relationship("User", back_populates="todo_lists")
    items = relationship("TodoItem", back_populates="list", cascade="all, delete-orphan")

class TodoItem(Base):
    __tablename__ = "todo_items"
    id = Column(Integer, primary_key=True)
    title = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    due_at = Column(DateTime(timezone=True), nullable=True)
    completed = Column(Boolean, default=False)
    list_id = Column(Integer, ForeignKey("todo_lists.id"), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    list = relationship("TodoList", back_populates="items")
