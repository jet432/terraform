from fastapi import APIRouter, Depends, status

from app.api.deps import get_container, get_optional_current_user
from app.models.user import UserModel
from app.schemas.auth import LoginRequest, LoginResponse, RegisterRequest, UserResponse
from app.services.container import ServiceContainer

router = APIRouter(prefix="/auth", tags=["auth"])


def _to_user_response(user: UserModel) -> UserResponse:
    return UserResponse(
        id=user.id,
        email=user.email,
        role=user.role,
        managed_team_ids=user.managed_team_ids,
        metadata=user.metadata,
        created_at=user.created_at,
        updated_at=user.updated_at,
    )


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(
    payload: RegisterRequest,
    container: ServiceContainer = Depends(get_container),
    current_user: UserModel | None = Depends(get_optional_current_user),
) -> UserResponse:
    user = await container.auth_service.register(payload, current_user)
    return _to_user_response(user)


@router.post("/login", response_model=LoginResponse)
async def login(
    payload: LoginRequest,
    container: ServiceContainer = Depends(get_container),
) -> LoginResponse:
    token, user = await container.auth_service.login(email=payload.email, password=payload.password)
    return LoginResponse(access_token=token, role=user.role, user=_to_user_response(user))
