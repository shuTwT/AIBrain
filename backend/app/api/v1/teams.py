from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.deps import get_admin_user, get_current_user
from app.models import User
from app.repositories.team import TeamRepository
from app.schemas import ApiResponse, success
from app.schemas.team import TeamCreate, TeamMemberCreate, TeamMemberResponse, TeamResponse, TeamUpdate

router = APIRouter()


@router.get("")
async def list_teams(
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    repo = TeamRepository(db)
    if current_user.is_admin:
        teams = await repo.get_all(page, page_size)
        total = await repo.count_all()
    else:
        teams = await repo.get_user_teams(current_user.id)
        total = len(teams)

    return success(
        data={
            "items": [TeamResponse.model_validate(t) for t in teams],
            "total": total,
            "page": page,
            "page_size": page_size,
        }
    )


@router.post("")
async def create_team(
    request: TeamCreate,
    current_user: User = Depends(get_admin_user),
    db: AsyncSession = Depends(get_db),
):
    repo = TeamRepository(db)
    team = await repo.create(request.name, current_user.id, request.description)
    await repo.add_member(team.id, current_user.id, "admin")
    return success(data=TeamResponse.model_validate(team))


@router.get("/{team_id}")
async def get_team(
    team_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    repo = TeamRepository(db)
    team = await repo.get_by_id(team_id)
    if not team:
        raise HTTPException(status_code=404, detail="Team not found")
    return success(data=TeamResponse.model_validate(team))


@router.patch("/{team_id}")
async def update_team(
    team_id: UUID,
    request: TeamUpdate,
    current_user: User = Depends(get_admin_user),
    db: AsyncSession = Depends(get_db),
):
    repo = TeamRepository(db)
    team = await repo.get_by_id(team_id)
    if not team:
        raise HTTPException(status_code=404, detail="Team not found")

    team = await repo.update(team, name=request.name, description=request.description)
    return success(data=TeamResponse.model_validate(team))


@router.delete("/{team_id}")
async def delete_team(
    team_id: UUID,
    current_user: User = Depends(get_admin_user),
    db: AsyncSession = Depends(get_db),
):
    repo = TeamRepository(db)
    team = await repo.get_by_id(team_id)
    if not team:
        raise HTTPException(status_code=404, detail="Team not found")

    await repo.delete(team)
    return success(data={"message": "Team deleted"})


@router.get("/{team_id}/members")
async def list_team_members(
    team_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    repo = TeamRepository(db)
    team = await repo.get_by_id(team_id)
    if not team:
        raise HTTPException(status_code=404, detail="Team not found")

    members = await repo.get_members(team_id)
    return success(data=[TeamMemberResponse.model_validate(m) for m in members])


@router.post("/{team_id}/members")
async def add_team_member(
    team_id: UUID,
    request: TeamMemberCreate,
    current_user: User = Depends(get_admin_user),
    db: AsyncSession = Depends(get_db),
):
    repo = TeamRepository(db)
    team = await repo.get_by_id(team_id)
    if not team:
        raise HTTPException(status_code=404, detail="Team not found")

    member = await repo.add_member(team_id, request.user_id, request.role)
    return success(data=TeamMemberResponse.model_validate(member))


@router.delete("/{team_id}/members/{user_id}")
async def remove_team_member(
    team_id: UUID,
    user_id: UUID,
    current_user: User = Depends(get_admin_user),
    db: AsyncSession = Depends(get_db),
):
    repo = TeamRepository(db)
    team = await repo.get_by_id(team_id)
    if not team:
        raise HTTPException(status_code=404, detail="Team not found")

    await repo.remove_member(team_id, user_id)
    return success(data={"message": "Member removed"})