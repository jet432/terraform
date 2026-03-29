from fastapi import APIRouter, Depends

from app.api.deps import get_container, get_current_user, require_roles
from app.models.user import UserModel
from app.schemas.metadata import MetadataResponse, MetadataUpdate
from app.services.container import ServiceContainer

router = APIRouter(prefix="/metadata", tags=["metadata"])


@router.get("/{resource}/{resource_id}", response_model=MetadataResponse)
async def get_metadata(
    resource: str,
    resource_id: str,
    container: ServiceContainer = Depends(get_container),
    _: UserModel = Depends(get_current_user),
) -> MetadataResponse:
    metadata = await container.metadata_service.get_metadata(resource, resource_id)
    return MetadataResponse(resource=resource, resource_id=resource_id, metadata=metadata)


@router.put("/{resource}/{resource_id}", response_model=MetadataResponse)
async def update_metadata(
    resource: str,
    resource_id: str,
    payload: MetadataUpdate,
    container: ServiceContainer = Depends(get_container),
    user: UserModel = Depends(require_roles("admin", "manager")),
) -> MetadataResponse:
    metadata = await container.metadata_service.update_metadata(
        resource=resource,
        resource_id=resource_id,
        metadata=payload.metadata,
        user=user,
    )
    return MetadataResponse(resource=resource, resource_id=resource_id, metadata=metadata)
