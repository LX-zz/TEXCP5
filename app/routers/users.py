from typing import Annotated

from fastapi import APIRouter, Depends

from app.dependencies import get_current_user
from app.schemas import UserRead


router = APIRouter(prefix="/users", tags=["users"])


CurrentUser = Annotated[UserRead, Depends(get_current_user)]


@router.get("/me", response_model=UserRead)
async def get_me(current_user: CurrentUser) -> UserRead:
    return current_user


@router.get("/{user_id}", response_model=UserRead)
async def get_user(user_id: int, current_user: CurrentUser) -> UserRead:
    if user_id == current_user.id:
        return current_user
    return UserRead(id=user_id, role="user")
