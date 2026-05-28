from typing import Any
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Team, TeamMember, TeamRole


class TeamRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(self, name: str, created_by: UUID, description: str | None = None) -> Team:
        team = Team(name=name, description=description, created_by=created_by)
        self.db.add(team)
        await self.db.flush()
        return team

    async def get_by_id(self, team_id: UUID) -> Team | None:
        result = await self.db.execute(select(Team).where(Team.id == team_id))
        return result.scalar_one_or_none()

    async def get_all(self, page: int = 1, page_size: int = 20) -> list[Team]:
        offset = (page - 1) * page_size
        result = await self.db.execute(select(Team).order_by(Team.created_at.desc()).offset(offset).limit(page_size))
        return list(result.scalars().all())

    async def count_all(self) -> int:
        result = await self.db.execute(select(func.count(Team.id)))
        return result.scalar() or 0

    async def update(self, team: Team, **kwargs: Any) -> Team:
        for key, value in kwargs.items():
            if value is not None:
                setattr(team, key, value)
        await self.db.flush()
        return team

    async def delete(self, team: Team) -> None:
        await self.db.delete(team)

    async def add_member(self, team_id: UUID, user_id: UUID, role: str = "member") -> TeamMember:
        member = TeamMember(team_id=team_id, user_id=user_id, role=role)
        self.db.add(member)
        await self.db.flush()
        return member

    async def remove_member(self, team_id: UUID, user_id: UUID) -> None:
        result = await self.db.execute(
            select(TeamMember).where(TeamMember.team_id == team_id, TeamMember.user_id == user_id)
        )
        member = result.scalar_one_or_none()
        if member:
            await self.db.delete(member)

    async def get_members(self, team_id: UUID) -> list[TeamMember]:
        result = await self.db.execute(select(TeamMember).where(TeamMember.team_id == team_id))
        return list(result.scalars().all())

    async def get_user_teams(self, user_id: UUID) -> list[Team]:
        result = await self.db.execute(
            select(Team)
            .join(TeamMember)
            .where(TeamMember.user_id == user_id)
            .order_by(Team.created_at.desc())
        )
        return list(result.scalars().all())
