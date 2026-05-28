from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict

from app.models.user import AuthSource, SystemRole, UserStatus


class UserBase(BaseModel):
    username: str
    email: str | None = None
    display_name: str | None = None
    avatar_url: str | None = None


class UserCreate(UserBase):
    password: str | None = None
    auth_source: AuthSource = AuthSource.LOCAL
    system_role: SystemRole = SystemRole.MEMBER


class UserUpdate(BaseModel):
    display_name: str | None = None
    avatar_url: str | None = None
    status: UserStatus | None = None
    system_role: SystemRole | None = None


class UserResponse(UserBase):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    auth_source: AuthSource
    system_role: SystemRole
    status: UserStatus
    last_login_at: datetime | None = None
    created_at: datetime
    updated_at: datetime
