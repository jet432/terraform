from datetime import datetime
from typing import TypeAlias

from pydantic import BaseModel, Field

MetadataValue: TypeAlias = str | int | float | bool


class AuditBaseModel(BaseModel):
    id: str
    metadata: dict[str, MetadataValue] = Field(default_factory=dict)
    created_at: datetime
    updated_at: datetime
