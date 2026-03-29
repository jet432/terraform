from fastapi import APIRouter, Depends, Query, status

from app.api.deps import get_container, get_current_user, require_roles
from app.models.user import UserModel
from app.schemas.achievement import (
    AchievementCreate,
    AchievementListResponse,
    AchievementResponse,
    AchievementUpdate,
)
from app.services.container import ServiceContainer

router = APIRouter(prefix="/achievements", tags=["achievements"])


@router.get("", response_model=AchievementListResponse)
async def list_achievements(
    search: str | None = None,
    team_id: str | None = None,
    month: str | None = None,
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=25, ge=1, le=100),
    container: ServiceContainer = Depends(get_container),
    _: UserModel = Depends(get_current_user),
) -> AchievementListResponse:
    items, total = await container.achievement_service.list(
        team_id=team_id,
        month=month,
        search=search,
        skip=skip,
        limit=limit,
    )
    return AchievementListResponse(
        total=total,
        skip=skip,
        limit=limit,
        items=[AchievementResponse(**item.model_dump()) for item in items],
    )


@router.get("/{achievement_id}", response_model=AchievementResponse)
async def get_achievement(
    achievement_id: str,
    container: ServiceContainer = Depends(get_container),
    _: UserModel = Depends(get_current_user),
) -> AchievementResponse:
    achievement = await container.achievement_service.get(achievement_id)
    return AchievementResponse(**achievement.model_dump())


@router.post("", response_model=AchievementResponse, status_code=status.HTTP_201_CREATED)
async def create_achievement(
    payload: AchievementCreate,
    container: ServiceContainer = Depends(get_container),
    user: UserModel = Depends(require_roles("admin", "manager")),
) -> AchievementResponse:
    achievement = await container.achievement_service.create(payload, user)
    return AchievementResponse(**achievement.model_dump())


@router.put("/{achievement_id}", response_model=AchievementResponse)
async def update_achievement(
    achievement_id: str,
    payload: AchievementUpdate,
    container: ServiceContainer = Depends(get_container),
    user: UserModel = Depends(require_roles("admin", "manager")),
) -> AchievementResponse:
    achievement = await container.achievement_service.update(achievement_id, payload, user)
    return AchievementResponse(**achievement.model_dump())


@router.delete("/{achievement_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_achievement(
    achievement_id: str,
    container: ServiceContainer = Depends(get_container),
    user: UserModel = Depends(require_roles("admin", "manager")),
) -> None:
    await container.achievement_service.delete(achievement_id, user)
