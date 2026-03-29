from __future__ import annotations

from datetime import datetime, timezone

from app.models.achievement import AchievementModel
from app.models.user import UserModel
from app.schemas.achievement import AchievementCreate, AchievementUpdate
from app.services.access import ensure_team_scope
from app.services.database import Collection
from app.services.errors import BadRequestError, NotFoundError
from app.services.id_generator import generate_prefixed_id


class AchievementService:
    def __init__(self, achievements: Collection, teams: Collection) -> None:
        self.achievements = achievements
        self.teams = teams

    async def list(
        self,
        *,
        team_id: str | None,
        month: str | None,
        search: str | None,
        skip: int,
        limit: int,
    ) -> tuple[list[AchievementModel], int]:
        filters = {"team_id": team_id, "month": month}
        items = await self.achievements.list(
            filters=filters,
            search=search,
            search_fields=["description", "month"],
            skip=skip,
            limit=limit,
        )
        total = await self.achievements.count(filters=filters, search=search, search_fields=["description", "month"])
        return [AchievementModel(**item) for item in items], total

    async def get(self, achievement_id: str) -> AchievementModel:
        item = await self.achievements.get_by_id(achievement_id)
        if item is None:
            raise NotFoundError("Achievement not found")
        return AchievementModel(**item)

    async def create(self, payload: AchievementCreate, user: UserModel) -> AchievementModel:
        team = await self.teams.get_by_id(payload.team_id)
        if team is None:
            raise BadRequestError("team_id does not reference an existing team")
        ensure_team_scope(user, payload.team_id)

        now = datetime.now(timezone.utc)
        achievement_id = await generate_prefixed_id(self.achievements, "ACH")
        achievement = AchievementModel(
            id=achievement_id,
            team_id=payload.team_id,
            month=payload.month,
            description=payload.description,
            metadata=payload.metadata,
            created_at=now,
            updated_at=now,
        )
        await self.achievements.create(achievement.model_dump())
        return achievement

    async def update(self, achievement_id: str, payload: AchievementUpdate, user: UserModel) -> AchievementModel:
        existing = await self.get(achievement_id)
        target_team_id = payload.team_id or existing.team_id
        ensure_team_scope(user, target_team_id)

        if payload.team_id:
            team = await self.teams.get_by_id(payload.team_id)
            if team is None:
                raise BadRequestError("team_id does not reference an existing team")

        changes = payload.model_dump(exclude_unset=True)
        updated = await self.achievements.update(achievement_id, changes)
        if updated is None:
            raise NotFoundError("Achievement not found")
        return AchievementModel(**updated)

    async def delete(self, achievement_id: str, user: UserModel) -> None:
        existing = await self.get(achievement_id)
        ensure_team_scope(user, existing.team_id)

        deleted = await self.achievements.delete(achievement_id)
        if not deleted:
            raise NotFoundError("Achievement not found")
