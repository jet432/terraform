from pydantic import Field

from app.models.common import AuditBaseModel


class TeamModel(AuditBaseModel):
    name: str = Field(min_length=1, max_length=120)
    location: str = Field(min_length=1, max_length=120)
    leader_id: str | None = None
