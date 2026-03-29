from __future__ import annotations

from app.models.user import UserModel
from app.services.access import ensure_team_scope
from app.services.database import Collection
from app.services.errors import BadRequestError, NotFoundError


class MetadataService:
    def __init__(self, teams: Collection, members: Collection, achievements: Collection) -> None:
        self.teams = teams
        self.members = members
        self.achievements = achievements

    async def _resolve_resource(self, resource: str, resource_id: str) -> tuple[dict, str | None]:
        if resource == "teams":
            record = await self.teams.get_by_id(resource_id)
            return record, resource_id
        if resource == "members":
            record = await self.members.get_by_id(resource_id)
            return record, record.get("team_id") if record else None
        if resource == "achievements":
            record = await self.achievements.get_by_id(resource_id)
            return record, record.get("team_id") if record else None
        raise BadRequestError("Unsupported metadata resource")

    async def get_metadata(self, resource: str, resource_id: str) -> dict[str, str | int | float | bool]:
        record, _ = await self._resolve_resource(resource, resource_id)
        if record is None:
            raise NotFoundError("Resource not found")
        metadata = record.get("metadata")
        if not isinstance(metadata, dict):
            return {}
        return metadata

    async def update_metadata(
        self,
        *,
        resource: str,
        resource_id: str,
        metadata: dict[str, str | int | float | bool],
        user: UserModel,
    ) -> dict[str, str | int | float | bool]:
        record, team_id = await self._resolve_resource(resource, resource_id)
        if record is None:
            raise NotFoundError("Resource not found")

        if team_id:
            ensure_team_scope(user, team_id)

        if resource == "teams":
            updated = await self.teams.update(resource_id, {"metadata": metadata})
        elif resource == "members":
            updated = await self.members.update(resource_id, {"metadata": metadata})
        else:
            updated = await self.achievements.update(resource_id, {"metadata": metadata})

        if updated is None:
            raise NotFoundError("Resource not found")
        updated_metadata = updated.get("metadata")
        return updated_metadata if isinstance(updated_metadata, dict) else {}
