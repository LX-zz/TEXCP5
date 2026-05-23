from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status

from app.dependencies import get_current_user, get_storage
from app.schemas import TaskCreate, TaskRead, TaskStatus, TaskStatusUpdate, UserRead
from app.storage import TaskStorage


router = APIRouter(prefix="/tasks", tags=["tasks"])


CurrentUser = Annotated[UserRead, Depends(get_current_user)]
Storage = Annotated[TaskStorage, Depends(get_storage)]


def _get_owned_task(storage: TaskStorage, task_id: int, owner_id: int) -> dict:
    task = storage.get(task_id)
    if task is None or task["owner_id"] != owner_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found",
        )
    return task


@router.post("", response_model=TaskRead, status_code=status.HTTP_201_CREATED)
async def create_task(
    payload: TaskCreate,
    current_user: CurrentUser,
    storage: Storage,
) -> dict:
    return storage.create(payload, owner_id=current_user.id)


@router.get("", response_model=list[TaskRead])
async def list_tasks(
    current_user: CurrentUser,
    storage: Storage,
    task_status: Annotated[TaskStatus | None, Query(alias="status")] = None,
    min_priority: Annotated[int | None, Query(ge=1, le=5)] = None,
) -> list[dict]:
    return storage.list_for_owner(
        owner_id=current_user.id,
        status=task_status,
        min_priority=min_priority,
    )


@router.get("/{task_id}", response_model=TaskRead)
async def get_task(task_id: int, current_user: CurrentUser, storage: Storage) -> dict:
    return _get_owned_task(storage, task_id, current_user.id)


@router.patch("/{task_id}/status", response_model=TaskRead)
async def update_task_status(
    task_id: int,
    payload: TaskStatusUpdate,
    current_user: CurrentUser,
    storage: Storage,
) -> dict:
    _get_owned_task(storage, task_id, current_user.id)
    updated_task = storage.update_status(task_id, payload.status)
    if updated_task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found",
        )
    return updated_task


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_task(task_id: int, current_user: CurrentUser, storage: Storage) -> Response:
    _get_owned_task(storage, task_id, current_user.id)
    storage.delete(task_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
