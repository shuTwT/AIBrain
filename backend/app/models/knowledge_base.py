import enum
from typing import TYPE_CHECKING, Any

from sqlalchemy import ForeignKey, String, Text, UniqueConstraint
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base

if TYPE_CHECKING:
    from app.models.user import User
    from app.models.team import Team
    from app.models.document import Document


class KBStatus(str, enum.Enum):
    ACTIVE = "active"
    ARCHIVED = "archived"


class KBMemberRole(str, enum.Enum):
    ADMIN = "admin"
    EDITOR = "editor"
    VIEWER = "viewer"


class KnowledgeBase(Base):
    __tablename__ = "knowledge_bases"

    name: Mapped[str] = mapped_column(String(128), nullable=False, index=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    icon: Mapped[str | None] = mapped_column(String(32), nullable=True)
    color: Mapped[str | None] = mapped_column(String(16), nullable=True)
    team_id: Mapped[str] = mapped_column(ForeignKey("teams.id"), nullable=False, index=True)
    embedding_model: Mapped[str] = mapped_column(String(128), nullable=False, default="Qwen/Qwen3-Embedding-8B")
    chunk_config: Mapped[dict[str, Any]] = mapped_column(
        JSONB, nullable=False, default=lambda: {"chunk_size": 512, "chunk_overlap": 64}
    )
    retrieval_config: Mapped[dict[str, Any]] = mapped_column(
        JSONB, nullable=False, default=lambda: {"top_k": 5, "score_threshold": 0.7}
    )
    prompt_template: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[KBStatus] = mapped_column(String(16), nullable=False, default=KBStatus.ACTIVE)
    created_by: Mapped[str] = mapped_column(ForeignKey("users.id"), nullable=True)

    team: Mapped["Team"] = relationship(back_populates="knowledge_bases")
    created_by_user: Mapped["User"] = relationship(back_populates="created_kbs")
    documents: Mapped[list["Document"]] = relationship(back_populates="knowledge_base", cascade="all, delete-orphan")
    members: Mapped[list["KBMember"]] = relationship(back_populates="knowledge_base", cascade="all, delete-orphan")


class KBMember(Base):
    __tablename__ = "kb_members"
    __table_args__ = (UniqueConstraint("knowledge_base_id", "user_id"),)

    knowledge_base_id: Mapped[str] = mapped_column(ForeignKey("knowledge_bases.id"), nullable=False, index=True)
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id"), nullable=False, index=True)
    role: Mapped[KBMemberRole] = mapped_column(String(16), nullable=False, default=KBMemberRole.VIEWER)

    knowledge_base: Mapped["KnowledgeBase"] = relationship(back_populates="members")
    user: Mapped["User"] = relationship(back_populates="kb_memberships")
