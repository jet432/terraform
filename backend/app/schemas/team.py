from datetime import datetime

from pydantic import BaseModel, Field


class TeamBase(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    location: str = Field(min_length=1, max_length=120)
    leader_id: str | None = None
    metadata: dict[str, str | int | float | bool] = Field(default_factory=dict)


class TeamCreate(TeamBase):
    pass


class TeamUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=120)
    location: str | None = Field(default=None, min_length=1, max_length=120)
    leader_id: str | None = None
    metadata: dict[str, str | int | float | bool] | None = None


class TeamResponse(TeamBase):
    id: str
    created_at: datetime
    updated_at: datetime


class TeamListResponse(BaseModel):
    total: int
    skip: int
    limit: int
    items: list[TeamResponse]
