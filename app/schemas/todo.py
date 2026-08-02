from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict


class PriorityBase(BaseModel):
    name: str
    level: int = 0
    color: Optional[str] = None


class PriorityCreate(PriorityBase):
    pass


class PriorityRead(PriorityBase):
    id: int

    model_config = ConfigDict(from_attributes=True)


class TodoBase(BaseModel):
    title: str


class TodoCreate(TodoBase):
    priority_id: Optional[int] = None
    due_date: Optional[datetime] = None


class TodoUpdate(BaseModel):
    title: Optional[str] = None
    completed: Optional[bool] = None
    priority_id: Optional[int] = None
    due_date: Optional[datetime] = None


class TodoRead(TodoBase):
    id: int
    completed: bool
    due_date: Optional[datetime] = None
    priority_id: Optional[int] = None
    priority: Optional[PriorityRead] = None
    created_at: datetime
    updated_at: datetime


    model_config = ConfigDict(from_attributes=True)
