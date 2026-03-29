from pydantic import Field

from app.models.common import AuditBaseModel


class AchievementModel(AuditBaseModel):
    team_id: str = Field(min_length=1)
    month: str = Field(pattern=r"^\d{4}-(0[1-9]|1[0-2])$")
    description: str = Field(min_length=1, max_length=500)
