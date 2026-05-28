import logging

from sqlalchemy import select

from app.core.config import get_settings
from app.core.database import async_session_factory
from app.core.security import get_password_hash
from app.models import AuthSource, SystemRole, User, UserStatus

logger = logging.getLogger(__name__)


async def seed_admin() -> None:
    settings = get_settings()

    async with async_session_factory() as session:
        try:
            result = await session.execute(
                select(User).where(User.system_role == SystemRole.ADMIN)
            )
            existing = result.scalar_one_or_none()

            if existing:
                logger.info("Admin user already exists: %s", existing.username)
                return

            admin = User(
                username=settings.default_admin_username,
                hashed_password=get_password_hash(settings.default_admin_password),
                display_name="System Admin",
                auth_source=AuthSource.LOCAL,
                system_role=SystemRole.ADMIN,
                status=UserStatus.ACTIVE,
            )
            session.add(admin)
            await session.commit()

            logger.info(
                "Default admin created — username: %s",
                settings.default_admin_username,
            )
        except Exception:
            await session.rollback()
            logger.exception("Failed to seed admin user")
            raise
