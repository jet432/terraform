from datetime import datetime

from pydantic import BaseModel, Field


class MemberBase(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    role: str = Field(min_length=1, max_length=120)
    team_id: str = Field(min_length=1)
    is_leader: bool = False
    is_direct_staff: bool = True
    reports_to_member_id: str | None = None
    metadata: dict[str, str | int | float | bool] = Field(default_factory=dict)


class MemberCreate(MemberBase):
    pass


class MemberUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=120)
    role: str | None = Field(default=None, min_length=1, max_length=120)
    team_id: str | None = Field(default=None, min_length=1)
    is_leader: bool | None = None
    is_direct_staff: bool | None = None
    reports_to_member_id: str | None = None
    metadata: dict[str, str | int | float | bool] | None = None


class MemberResponse(MemberBase):
    id: str
    created_at: datetime
    updated_at: datetime


class MemberListResponse(BaseModel):
    total: int
    skip: int
    limit: int
    items: list[MemberResponse]
