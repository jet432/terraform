from datetime import datetime

from pydantic import BaseModel, Field


class UserModel(BaseModel):
    id: str
    email: str = Field(min_length=5, max_length=255)
    role: str = Field(min_length=1, max_length=40)
    password_hash: str
    managed_team_ids: list[str] = Field(default_factory=list)
    metadata: dict[str, str | int | float | bool] = Field(default_factory=dict)
    created_at: datetime
    updated_at: datetime
