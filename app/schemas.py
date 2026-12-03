from datetime import date, datetime
from pydantic import BaseModel, ConfigDict, EmailStr, Field
from app.models import TaskStatus

class UserCreate(BaseModel):
    email : EmailStr
    password: str = Field(min_length=8, max_length=72)


class UserRead(BaseModel):
    id: int
    email : EmailStr
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class TaskCreate(BaseModel):
    title: str = Field(min_length=1, max_length=100)
    description: str | None = None
    status: TaskStatus = TaskStatus.todo
    due_date: date | None = None

class TaskUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=100)
    description: str | None = None
    status : TaskStatus | None = None
    due_date: date | None = None

class TaskRead(BaseModel):
    id: int
    title: str
    description: str | None
    status: TaskStatus
    due_date: date | None
    created_at: datetime
    owner_id: int

    model_config = ConfigDict(from_attributes=True)