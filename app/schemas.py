from enum import Enum

from pydantic import BaseModel, Field


class TaskStatus(str, Enum):
    todo = "todo"
    in_progress = "in_progress"
    done = "done"


class TaskCreate(BaseModel):
    title: str = Field(..., min_length=3, max_length=80)
    description: str | None = None
    status: TaskStatus
    priority: int = Field(..., ge=1, le=5)


class TaskRead(TaskCreate):
    id: int
    owner_id: int


class TaskStatusUpdate(BaseModel):
    status: TaskStatus


class UserRead(BaseModel):
    id: int
    role: str = "user"


class AdminStats(BaseModel):
    total_tasks: int
    by_status: dict[str, int]


class RoomUsers(BaseModel):
    room_id: str
    users: list[str]


class HealthResponse(BaseModel):
    status: str
    env: str
