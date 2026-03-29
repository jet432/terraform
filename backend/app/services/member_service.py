from __future__ import annotations

from datetime import datetime, timezone

from app.models.member import MemberModel
from app.models.user import UserModel
from app.schemas.member import MemberCreate, MemberUpdate
from app.services.access import ensure_team_scope
from app.services.database import Collection
from app.services.errors import BadRequestError, NotFoundError
from app.services.id_generator import generate_prefixed_id


class MemberService:
    def __init__(self, members: Collection, teams: Collection) -> None:
        self.members = members
        self.teams = teams

    async def list(
        self,
        *,
        name: str | None,
        role: str | None,
        team_id: str | None,
        is_leader: bool | None,
        is_direct_staff: bool | None,
        search: str | None,
        skip: int,
        limit: int,
    ) -> tuple[list[MemberModel], int]:
        filters = {
            "role": role,
            "team_id": team_id,
            "is_leader": is_leader,
            "is_direct_staff": is_direct_staff,
        }
        items = await self.members.list(
            filters=filters,
            search=search or name,
            search_fields=["name", "role"],
            skip=skip,
            limit=limit,
        )
        total = await self.members.count(filters=filters, search=search or name, search_fields=["name", "role"])
        return [MemberModel(**item) for item in items], total

    async def get(self, member_id: str) -> MemberModel:
        item = await self.members.get_by_id(member_id)
        if item is None:
            raise NotFoundError("Member not found")
        return MemberModel(**item)

    async def create(self, payload: MemberCreate, user: UserModel) -> MemberModel:
        team = await self.teams.get_by_id(payload.team_id)
        if team is None:
            raise BadRequestError("team_id does not reference an existing team")
        ensure_team_scope(user, payload.team_id)

        if payload.reports_to_member_id:
            manager = await self.members.get_by_id(payload.reports_to_member_id)
            if manager is None:
                raise BadRequestError("reports_to_member_id does not reference an existing member")

        now = datetime.now(timezone.utc)
        member_id = await generate_prefixed_id(self.members, "MEM")
        member = MemberModel(
            id=member_id,
            name=payload.name,
            role=payload.role,
            team_id=payload.team_id,
            is_leader=payload.is_leader,
            is_direct_staff=payload.is_direct_staff,
            reports_to_member_id=payload.reports_to_member_id,
            metadata=payload.metadata,
            created_at=now,
            updated_at=now,
        )
        await self.members.create(member.model_dump())

        if member.is_leader:
            await self.teams.update(member.team_id, {"leader_id": member.id})

        return member

    async def update(self, member_id: str, payload: MemberUpdate, user: UserModel) -> MemberModel:
        existing = await self.get(member_id)
        target_team_id = payload.team_id or existing.team_id
        ensure_team_scope(user, target_team_id)

        if payload.team_id:
            team = await self.teams.get_by_id(payload.team_id)
            if team is None:
                raise BadRequestError("team_id does not reference an existing team")

        changes = payload.model_dump(exclude_unset=True)
        if payload.reports_to_member_id:
            manager = await self.members.get_by_id(payload.reports_to_member_id)
            if manager is None:
                raise BadRequestError("reports_to_member_id does not reference an existing member")

        updated = await self.members.update(member_id, changes)
        if updated is None:
            raise NotFoundError("Member not found")

        if changes.get("is_leader") is True:
            await self.teams.update(updated["team_id"], {"leader_id": member_id})

        if existing.is_leader and changes.get("is_leader") is False:
            team = await self.teams.get_by_id(existing.team_id)
            if team and team.get("leader_id") == member_id:
                await self.teams.update(existing.team_id, {"leader_id": None})

        return MemberModel(**updated)

    async def delete(self, member_id: str, user: UserModel) -> None:
        existing = await self.get(member_id)
        ensure_team_scope(user, existing.team_id)

        deleted = await self.members.delete(member_id)
        if not deleted:
            raise NotFoundError("Member not found")

        team = await self.teams.get_by_id(existing.team_id)
        if team and team.get("leader_id") == member_id:
            await self.teams.update(existing.team_id, {"leader_id": None})
