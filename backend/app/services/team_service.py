from __future__ import annotations

from datetime import datetime, timezone

from app.models.team import TeamModel
from app.models.user import UserModel
from app.services.access import ensure_team_scope
from app.schemas.team import TeamCreate, TeamUpdate
from app.services.database import Collection
from app.services.errors import BadRequestError, ForbiddenError, NotFoundError
from app.services.id_generator import generate_prefixed_id


class TeamService:
    def __init__(
        self,
        teams: Collection,
        members: Collection,
        achievements: Collection,
    ) -> None:
        self.teams = teams
        self.members = members
        self.achievements = achievements

    async def list(
        self,
        *,
        name: str | None,
        location: str | None,
        leader_id: str | None,
        search: str | None,
        skip: int,
        limit: int,
    ) -> tuple[list[TeamModel], int]:
        filters = {"location": location, "leader_id": leader_id}
        items = await self.teams.list(filters=filters, search=search or name, search_fields=["name", "location"], skip=skip, limit=limit)
        total = await self.teams.count(filters=filters, search=search or name, search_fields=["name", "location"])
        return [TeamModel(**item) for item in items], total

    async def get(self, team_id: str) -> TeamModel:
        item = await self.teams.get_by_id(team_id)
        if item is None:
            raise NotFoundError("Team not found")
        return TeamModel(**item)

    async def create(self, payload: TeamCreate, user: UserModel) -> TeamModel:
        if user.role != "admin":
            raise ForbiddenError("Only admins can create teams")

        now = datetime.now(timezone.utc)
        team_id = await generate_prefixed_id(self.teams, "TEAM")
        team = TeamModel(
            id=team_id,
            name=payload.name,
            location=payload.location,
            leader_id=payload.leader_id,
            metadata=payload.metadata,
            created_at=now,
            updated_at=now,
        )
        if payload.leader_id:
            leader = await self.members.get_by_id(payload.leader_id)
            if leader is None:
                raise BadRequestError("leader_id does not reference an existing member")

        await self.teams.create(team.model_dump())
        return team

    async def update(self, team_id: str, payload: TeamUpdate, user: UserModel) -> TeamModel:
        team = await self.get(team_id)
        ensure_team_scope(user, team.id)

        changes = payload.model_dump(exclude_unset=True)
        if "leader_id" in changes and changes["leader_id"]:
            leader = await self.members.get_by_id(changes["leader_id"])
            if leader is None:
                raise BadRequestError("leader_id does not reference an existing member")
            if leader.get("team_id") != team_id:
                raise BadRequestError("leader_id must belong to the same team")

        updated = await self.teams.update(team_id, changes)
        if updated is None:
            raise NotFoundError("Team not found")
        return TeamModel(**updated)

    async def delete(self, team_id: str, user: UserModel) -> None:
        team = await self.get(team_id)
        ensure_team_scope(user, team.id)

        members_count = await self.members.count({"team_id": team_id}, None, [])
        achievements_count = await self.achievements.count({"team_id": team_id}, None, [])
        if members_count > 0 or achievements_count > 0:
            raise BadRequestError("Cannot delete a team that still has members or achievements")

        deleted = await self.teams.delete(team_id)
        if not deleted:
            raise NotFoundError("Team not found")
