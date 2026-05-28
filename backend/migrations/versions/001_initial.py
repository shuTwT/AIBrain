from alembic.op import create_table, drop_table
from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String, Text, func
from sqlalchemy.dialects.postgresql import JSONB, UUID

revision = "001_initial"
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    create_table(
        "users",
        UUID(as_uuid=True).with_variant(String, "sqlite").column(primary_key=True, name="id"),
        String(64).column(unique=True, nullable=False, index=True, name="username"),
        String(255).column(unique=True, nullable=True, index=True, name="email"),
        String(128).column(nullable=True, name="display_name"),
        Text().column(nullable=True, name="avatar_url"),
        String(255).column(nullable=True, name="hashed_password"),
        String(16).column(nullable=False, name="auth_source"),
        String(255).column(nullable=True, name="auth_provider_id"),
        String(16).column(nullable=False, name="system_role"),
        String(16).column(nullable=False, name="status"),
        DateTime(timezone=True).column(nullable=True, name="last_login_at"),
        DateTime(timezone=True).column(server_default=func.now(), name="created_at"),
        DateTime(timezone=True).column(server_default=func.now(), name="updated_at"),
    )

    create_table(
        "teams",
        UUID(as_uuid=True).with_variant(String, "sqlite").column(primary_key=True, name="id"),
        String(128).column(unique=True, nullable=False, index=True, name="name"),
        Text().column(nullable=True, name="description"),
        UUID(as_uuid=True).column(ForeignKey("users.id"), nullable=True, name="created_by"),
        DateTime(timezone=True).column(server_default=func.now(), name="created_at"),
        DateTime(timezone=True).column(server_default=func.now(), name="updated_at"),
    )

    create_table(
        "team_members",
        UUID(as_uuid=True).with_variant(String, "sqlite").column(primary_key=True, name="id"),
        UUID(as_uuid=True).column(ForeignKey("teams.id"), nullable=False, index=True, name="team_id"),
        UUID(as_uuid=True).column(ForeignKey("users.id"), nullable=False, index=True, name="user_id"),
        String(16).column(nullable=False, name="role"),
        DateTime(timezone=True).column(server_default=func.now(), name="created_at"),
    )

    create_table(
        "knowledge_bases",
        UUID(as_uuid=True).with_variant(String, "sqlite").column(primary_key=True, name="id"),
        String(128).column(nullable=False, index=True, name="name"),
        Text().column(nullable=True, name="description"),
        String(32).column(nullable=True, name="icon"),
        String(16).column(nullable=True, name="color"),
        UUID(as_uuid=True).column(ForeignKey("teams.id"), nullable=False, index=True, name="team_id"),
        String(128).column(nullable=False, name="embedding_model"),
        JSONB().column(nullable=False, name="chunk_config"),
        JSONB().column(nullable=False, name="retrieval_config"),
        Text().column(nullable=True, name="prompt_template"),
        String(16).column(nullable=False, name="status"),
        UUID(as_uuid=True).column(ForeignKey("users.id"), nullable=True, name="created_by"),
        DateTime(timezone=True).column(server_default=func.now(), name="created_at"),
        DateTime(timezone=True).column(server_default=func.now(), name="updated_at"),
    )

    create_table(
        "kb_members",
        UUID(as_uuid=True).with_variant(String, "sqlite").column(primary_key=True, name="id"),
        UUID(as_uuid=True).column(ForeignKey("knowledge_bases.id"), nullable=False, index=True, name="knowledge_base_id"),
        UUID(as_uuid=True).column(ForeignKey("users.id"), nullable=False, index=True, name="user_id"),
        String(16).column(nullable=False, name="role"),
        DateTime(timezone=True).column(server_default=func.now(), name="created_at"),
    )

    create_table(
        "documents",
        UUID(as_uuid=True).with_variant(String, "sqlite").column(primary_key=True, name="id"),
        UUID(as_uuid=True).column(ForeignKey("knowledge_bases.id"), nullable=False, index=True, name="knowledge_base_id"),
        String(512).column(nullable=False, name="file_name"),
        Integer().column(nullable=False, name="file_size"),
        String(64).column(nullable=False, name="file_type"),
        String(512).column(nullable=False, name="storage_key"),
        Integer().column(nullable=False, default=0, name="chunk_count"),
        String(16).column(nullable=False, name="status"),
        Text().column(nullable=True, name="error_message"),
        UUID(as_uuid=True).column(ForeignKey("users.id"), nullable=True, name="uploaded_by"),
        JSONB().column(nullable=True, name="metadata"),
        DateTime(timezone=True).column(server_default=func.now(), name="created_at"),
        DateTime(timezone=True).column(server_default=func.now(), name="updated_at"),
    )

    create_table(
        "chat_sessions",
        UUID(as_uuid=True).with_variant(String, "sqlite").column(primary_key=True, name="id"),
        UUID(as_uuid=True).column(ForeignKey("users.id"), nullable=False, index=True, name="user_id"),
        String(256).column(nullable=True, name="title"),
        JSONB().column(nullable=True, name="knowledge_base_ids"),
        DateTime(timezone=True).column(server_default=func.now(), name="created_at"),
        DateTime(timezone=True).column(server_default=func.now(), name="updated_at"),
    )

    create_table(
        "chat_messages",
        UUID(as_uuid=True).with_variant(String, "sqlite").column(primary_key=True, name="id"),
        UUID(as_uuid=True).column(ForeignKey("chat_sessions.id"), nullable=False, index=True, name="session_id"),
        String(16).column(nullable=False, name="role"),
        Text().column(nullable=False, name="content"),
        JSONB().column(nullable=True, name="sources"),
        String(64).column(nullable=True, name="model_name"),
        JSONB().column(nullable=True, name="token_usage"),
        Integer().column(nullable=True, name="duration_ms"),
        DateTime(timezone=True).column(server_default=func.now(), name="created_at"),
    )

    create_table(
        "audit_logs",
        UUID(as_uuid=True).with_variant(String, "sqlite").column(primary_key=True, name="id"),
        UUID(as_uuid=True).column(ForeignKey("users.id"), nullable=True, index=True, name="user_id"),
        String(64).column(nullable=False, index=True, name="action"),
        String(32).column(nullable=True, name="target_type"),
        UUID(as_uuid=True).column(nullable=True, name="target_id"),
        JSONB().column(nullable=True, name="detail"),
        String(45).column(nullable=True, name="ip_address"),
        DateTime(timezone=True).column(server_default=func.now(), name="created_at"),
    )


def downgrade():
    drop_table("audit_logs")
    drop_table("chat_messages")
    drop_table("chat_sessions")
    drop_table("documents")
    drop_table("kb_members")
    drop_table("knowledge_bases")
    drop_table("team_members")
    drop_table("teams")
    drop_table("users")
