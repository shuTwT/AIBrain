from datetime import datetime
import enum
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, DateTime, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base

if TYPE_CHECKING:
    from app.models.team import Team, TeamMember
    from app.models.knowledge_base import KBMember, KnowledgeBase
    from app.models.chat import ChatSession
    from app.models.document import Document


class AuthSource(str, enum.Enum):
    OIDC = "oidc"
    LOCAL = "local"


class UserStatus(str, enum.Enum):
    ACTIVE = "active"
    DISABLED = "disabled"


class SystemRole(str, enum.Enum):
    ADMIN = "admin"
    MEMBER = "member"


class User(Base):
    __tablename__ = "users"

    username: Mapped[str] = mapped_column(String(64), unique=True, nullable=False, index=True)
    email: Mapped[str | None] = mapped_column(String(255), unique=True, nullable=True, index=True)
    display_name: Mapped[str | None] = mapped_column(String(128), nullable=True)
    avatar_url: Mapped[str | None] = mapped_column(Text, nullable=True)
    hashed_password: Mapped[str | None] = mapped_column(String(255), nullable=True)
    auth_source: Mapped[AuthSource] = mapped_column(String(16), nullable=False, default=AuthSource.OIDC)
    auth_provider_id: Mapped[str | None] = mapped_column(String(255), nullable=True)
    system_role: Mapped[SystemRole] = mapped_column(String(16), nullable=False, default=SystemRole.MEMBER)
    status: Mapped[UserStatus] = mapped_column(String(16), nullable=False, default=UserStatus.ACTIVE)
    last_login_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    team_memberships: Mapped[list["TeamMember"]] = relationship(back_populates="user", cascade="all, delete-orphan")
    kb_memberships: Mapped[list["KBMember"]] = relationship(back_populates="user", cascade="all, delete-orphan")
    chat_sessions: Mapped[list["ChatSession"]] = relationship(back_populates="user", cascade="all, delete-orphan")
    created_teams: Mapped[list["Team"]] = relationship(back_populates="created_by_user")
    created_kbs: Mapped[list["KnowledgeBase"]] = relationship(back_populates="created_by_user")
    uploaded_documents: Mapped[list["Document"]] = relationship(back_populates="uploaded_by_user")

    @property
    def is_active(self) -> bool:
        return self.status == UserStatus.ACTIVE

    @property
    def is_admin(self) -> bool:
        return self.system_role == SystemRole.ADMIN
