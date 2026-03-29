from fastapi import APIRouter, Depends, Query, status

from app.api.deps import get_container, get_current_user, require_roles
from app.models.user import UserModel
from app.schemas.member import MemberCreate, MemberListResponse, MemberResponse, MemberUpdate
from app.services.container import ServiceContainer

router = APIRouter(prefix="/members", tags=["members"])


@router.get("", response_model=MemberListResponse)
async def list_members(
    search: str | None = None,
    name: str | None = None,
    role: str | None = None,
    team_id: str | None = None,
    is_leader: bool | None = None,
    is_direct_staff: bool | None = None,
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=25, ge=1, le=100),
    container: ServiceContainer = Depends(get_container),
    _: UserModel = Depends(get_current_user),
) -> MemberListResponse:
    items, total = await container.member_service.list(
        name=name,
        role=role,
        team_id=team_id,
        is_leader=is_leader,
        is_direct_staff=is_direct_staff,
        search=search,
        skip=skip,
        limit=limit,
    )
    return MemberListResponse(total=total, skip=skip, limit=limit, items=[MemberResponse(**item.model_dump()) for item in items])


@router.get("/{member_id}", response_model=MemberResponse)
async def get_member(
    member_id: str,
    container: ServiceContainer = Depends(get_container),
    _: UserModel = Depends(get_current_user),
) -> MemberResponse:
    member = await container.member_service.get(member_id)
    return MemberResponse(**member.model_dump())


@router.post("", response_model=MemberResponse, status_code=status.HTTP_201_CREATED)
async def create_member(
    payload: MemberCreate,
    container: ServiceContainer = Depends(get_container),
    user: UserModel = Depends(require_roles("admin", "manager")),
) -> MemberResponse:
    member = await container.member_service.create(payload, user)
    return MemberResponse(**member.model_dump())


@router.put("/{member_id}", response_model=MemberResponse)
async def update_member(
    member_id: str,
    payload: MemberUpdate,
    container: ServiceContainer = Depends(get_container),
    user: UserModel = Depends(require_roles("admin", "manager")),
) -> MemberResponse:
    member = await container.member_service.update(member_id, payload, user)
    return MemberResponse(**member.model_dump())


@router.delete("/{member_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_member(
    member_id: str,
    container: ServiceContainer = Depends(get_container),
    user: UserModel = Depends(require_roles("admin", "manager")),
) -> None:
    await container.member_service.delete(member_id, user)
