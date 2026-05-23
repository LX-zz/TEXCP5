from typing import Annotated

from fastapi import Depends, Header, HTTPException, status

from app.schemas import UserRead
from app.storage import TaskStorage, task_storage


async def get_current_user(
    x_user_id: Annotated[str | None, Header(alias="X-User-Id")] = None,
    x_user_role: Annotated[str | None, Header(alias="X-User-Role")] = None,
) -> UserRead:
    try:
        if x_user_id is None:
            raise ValueError
        user_id = int(x_user_id)
    except (TypeError, ValueError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing X-User-Id",
        )

    return UserRead(id=user_id, role=x_user_role or "user")


async def require_admin(
    current_user: Annotated[UserRead, Depends(get_current_user)],
) -> UserRead:
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin role is required",
        )
    return current_user


async def get_storage() -> TaskStorage:
    return task_storage
