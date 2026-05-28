from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.deps import get_admin_user, get_current_user
from app.models import SystemRole, User, UserStatus
from app.schemas import ApiResponse, success
from app.schemas.user import UserResponse, UserUpdate

router = APIRouter()


@router.get("")
async def list_users(
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
    status: UserStatus | None = None,
    role: SystemRole | None = None,
    search: str | None = None,
    current_user: User = Depends(get_admin_user),
    db: AsyncSession = Depends(get_db),
):
    query = select(User)

    if status:
        query = query.where(User.status == status)
    if role:
        query = query.where(User.system_role == role)
    if search:
        query = query.where(
            User.username.ilike(f"%{search}%") | User.email.ilike(f"%{search}%")
        )

    query = query.order_by(User.created_at.desc())
    offset = (page - 1) * page_size

    result = await db.execute(query.offset(offset).limit(page_size))
    users = list(result.scalars().all())

    count_query = select(User)
    if status:
        count_query = count_query.where(User.status == status)
    if role:
        count_query = count_query.where(User.system_role == role)
    if search:
        count_query = count_query.where(
            User.username.ilike(f"%{search}%") | User.email.ilike(f"%{search}%")
        )

    from sqlalchemy import func

    count_result = await db.execute(select(func.count()).select_from(count_query.subquery()))
    total = count_result.scalar() or 0

    return success(
        data={
            "items": [UserResponse.model_validate(u) for u in users],
            "total": total,
            "page": page,
            "page_size": page_size,
        }
    )


@router.get("/me")
async def get_current_user_info(
    current_user: User = Depends(get_current_user),
):
    return success(data=UserResponse.model_validate(current_user))


@router.patch("/{user_id}")
async def update_user(
    user_id: UUID,
    request: UserUpdate,
    current_user: User = Depends(get_admin_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    if request.display_name is not None:
        user.display_name = request.display_name
    if request.status is not None:
        user.status = request.status
    if request.system_role is not None:
        user.system_role = request.system_role

    await db.flush()
    return success(data=UserResponse.model_validate(user))
