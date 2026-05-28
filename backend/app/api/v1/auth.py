import secrets
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import (
    create_access_token,
    create_refresh_token,
    get_password_hash,
    verify_password,
    verify_refresh_token,
)
from app.models import AuthSource, SystemRole, User, UserStatus
from app.schemas import ApiResponse, success
from app.schemas.auth import LoginRequest, OIDCCallbackRequest, RefreshTokenRequest, TokenResponse
from app.services.auth import oidc_service

router = APIRouter()

_state_store: dict[str, str] = {}


@router.get("/login")
async def login():
    state = secrets.token_urlsafe(16)
    _state_store[state] = "pending"
    redirect_url = await oidc_service.get_authorization_url(state)
    return success(data={"redirect_url": redirect_url, "state": state})


@router.get("/callback")
async def callback(
    code: Annotated[str, Query()],
    state: Annotated[str, Query()],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    if state not in _state_store:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid state")

    try:
        token = await oidc_service.exchange_code_for_token(code)
        user_info = await oidc_service.get_user_info(token["access_token"])

        auth_provider_id = user_info.get("sub")
        email = user_info.get("email")
        name = user_info.get("name") or user_info.get("preferred_username") or email

        result = await db.execute(
            select(User).where(User.auth_provider_id == auth_provider_id)
        )
        user = result.scalar_one_or_none()

        if not user:
            user = User(
                username=name or auth_provider_id,
                email=email,
                display_name=name,
                auth_source=AuthSource.OIDC,
                auth_provider_id=auth_provider_id,
                system_role=SystemRole.MEMBER,
                status=UserStatus.ACTIVE,
            )
            db.add(user)
            await db.flush()

        access_token = create_access_token({"sub": str(user.id)})
        refresh_token = create_refresh_token({"sub": str(user.id)})

        del _state_store[state]
        return success(
            data=TokenResponse(
                access_token=access_token,
                refresh_token=refresh_token,
            ).model_dump()
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"OIDC authentication failed: {str(e)}",
        )


@router.post("/login/local")
async def local_login(
    request: LoginRequest,
    db: Annotated[AsyncSession, Depends(get_db)],
):
    result = await db.execute(select(User).where(User.username == request.username))
    user = result.scalar_one_or_none()

    if not user or not user.hashed_password:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials",
        )

    if not verify_password(request.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials",
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User is disabled",
        )

    access_token = create_access_token({"sub": str(user.id)})
    refresh_token = create_refresh_token({"sub": str(user.id)})

    return success(
        data={
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer",
            "user": {
                "id": str(user.id),
                "username": user.username,
                "display_name": user.display_name,
                "role": user.system_role,
            },
        }
    )


@router.post("/refresh")
async def refresh_token(request: RefreshTokenRequest):
    payload = verify_refresh_token(request.refresh_token)
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token",
        )

    user_id = payload.get("sub")
    access_token = create_access_token({"sub": user_id})
    refresh_token = create_refresh_token({"sub": user_id})

    return success(
        data=TokenResponse(
            access_token=access_token,
            refresh_token=refresh_token,
        ).model_dump()
    )


@router.post("/logout")
async def logout():
    return success(data={"message": "Logged out"})


@router.post("/register")
async def register(
    request: LoginRequest,
    db: Annotated[AsyncSession, Depends(get_db)],
):
    result = await db.execute(select(User).where(User.username == request.username))
    if result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already exists",
        )

    user = User(
        username=request.username,
        hashed_password=get_password_hash(request.password),
        auth_source=AuthSource.LOCAL,
        system_role=SystemRole.MEMBER,
        status=UserStatus.ACTIVE,
    )
    db.add(user)
    await db.flush()

    return success(data={"user_id": str(user.id), "message": "User registered"})

