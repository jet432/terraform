from pydantic import Field

from app.models.common import AuditBaseModel


class MemberModel(AuditBaseModel):
    name: str = Field(min_length=1, max_length=120)
    role: str = Field(min_length=1, max_length=120)
    team_id: str = Field(min_length=1)
    is_leader: bool = False
    is_direct_staff: bool = True
    reports_to_member_id: str | None = None
