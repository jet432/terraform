from fastapi import APIRouter, Depends, Query, status

from app.api.deps import get_container, get_current_user, require_roles
from app.models.user import UserModel
from app.schemas.team import TeamCreate, TeamListResponse, TeamResponse, TeamUpdate
from app.services.container import ServiceContainer

router = APIRouter(prefix="/teams", tags=["teams"])


@router.get("", response_model=TeamListResponse)
async def list_teams(
    search: str | None = None,
    name: str | None = None,
    location: str | None = None,
    leader_id: str | None = None,
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=25, ge=1, le=100),
    container: ServiceContainer = Depends(get_container),
    _: UserModel = Depends(get_current_user),
) -> TeamListResponse:
    items, total = await container.team_service.list(
        name=name,
        location=location,
        leader_id=leader_id,
        search=search,
        skip=skip,
        limit=limit,
    )
    return TeamListResponse(total=total, skip=skip, limit=limit, items=[TeamResponse(**item.model_dump()) for item in items])


@router.get("/{team_id}", response_model=TeamResponse)
async def get_team(
    team_id: str,
    container: ServiceContainer = Depends(get_container),
    _: UserModel = Depends(get_current_user),
) -> TeamResponse:
    team = await container.team_service.get(team_id)
    return TeamResponse(**team.model_dump())


@router.post("", response_model=TeamResponse, status_code=status.HTTP_201_CREATED)
async def create_team(
    payload: TeamCreate,
    container: ServiceContainer = Depends(get_container),
    user: UserModel = Depends(require_roles("admin")),
) -> TeamResponse:
    team = await container.team_service.create(payload, user)
    return TeamResponse(**team.model_dump())


@router.put("/{team_id}", response_model=TeamResponse)
async def update_team(
    team_id: str,
    payload: TeamUpdate,
    container: ServiceContainer = Depends(get_container),
    user: UserModel = Depends(require_roles("admin", "manager")),
) -> TeamResponse:
    team = await container.team_service.update(team_id, payload, user)
    return TeamResponse(**team.model_dump())


@router.delete("/{team_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_team(
    team_id: str,
    container: ServiceContainer = Depends(get_container),
    user: UserModel = Depends(require_roles("admin", "manager")),
) -> None:
    await container.team_service.delete(team_id, user)
