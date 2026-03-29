from pydantic import BaseModel, Field


class MetadataResponse(BaseModel):
    resource: str
    resource_id: str
    metadata: dict[str, str | int | float | bool] = Field(default_factory=dict)


class MetadataUpdate(BaseModel):
    metadata: dict[str, str | int | float | bool] = Field(default_factory=dict)
