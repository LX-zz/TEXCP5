from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Response, status

from app.dependencies import get_storage, require_admin
from app.schemas import AdminStats, UserRead
from app.storage import TaskStorage


router = APIRouter(prefix="/admin", tags=["admin"])


AdminUser = Annotated[UserRead, Depends(require_admin)]
Storage = Annotated[TaskStorage, Depends(get_storage)]


@router.get("/stats", response_model=AdminStats)
async def get_stats(_: AdminUser, storage: Storage) -> dict:
    return storage.stats()


@router.delete("/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_any_task(task_id: int, _: AdminUser, storage: Storage) -> Response:
    if not storage.delete(task_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found",
        )
    return Response(status_code=status.HTTP_204_NO_CONTENT)
