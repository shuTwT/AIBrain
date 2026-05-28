from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import KBMember, KBMemberRole, TeamMember, User


class PermissionService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def check_kb_permission(
        self, kb_id: UUID, user: User, required_role: KBMemberRole = KBMemberRole.VIEWER
    ) -> bool:
        if user.is_admin:
            return True

        result = await self.db.execute(
            select(KBMember).where(
                KBMember.knowledge_base_id == kb_id, KBMember.user_id == user.id
            )
        )
        member = result.scalar_one_or_none()
        if not member:
            return False

        role_hierarchy = {
            KBMemberRole.VIEWER: 1,
            KBMemberRole.EDITOR: 2,
            KBMemberRole.ADMIN: 3,
        }
        return role_hierarchy.get(member.role, 0) >= role_hierarchy.get(required_role, 0)

    async def check_team_permission(self, team_id: UUID, user: User, require_admin: bool = False) -> bool:
        if user.is_admin:
            return True

        result = await self.db.execute(
            select(TeamMember).where(TeamMember.team_id == team_id, TeamMember.user_id == user.id)
        )
        member = result.scalar_one_or_none()
        if not member:
            return False

        if require_admin:
            return member.role == "admin"
        return True

    async def get_user_accessible_kb_ids(self, user: User) -> list[UUID]:
        if user.is_admin:
            result = await self.db.execute(select(KBMember.knowledge_base_id))
            return [row[0] for row in result.all()]

        result = await self.db.execute(
            select(KBMember.knowledge_base_id).where(KBMember.user_id == user.id)
        )
        return [row[0] for row in result.all()]
