from datetime import datetime

from pydantic import BaseModel, Field


class AchievementBase(BaseModel):
    team_id: str = Field(min_length=1)
    month: str = Field(pattern=r"^\d{4}-(0[1-9]|1[0-2])$")
    description: str = Field(min_length=1, max_length=500)
    metadata: dict[str, str | int | float | bool] = Field(default_factory=dict)


class AchievementCreate(AchievementBase):
    pass


class AchievementUpdate(BaseModel):
    team_id: str | None = Field(default=None, min_length=1)
    month: str | None = Field(default=None, pattern=r"^\d{4}-(0[1-9]|1[0-2])$")
    description: str | None = Field(default=None, min_length=1, max_length=500)
    metadata: dict[str, str | int | float | bool] | None = None


class AchievementResponse(AchievementBase):
    id: str
    created_at: datetime
    updated_at: datetime


class AchievementListResponse(BaseModel):
    total: int
    skip: int
    limit: int
    items: list[AchievementResponse]
