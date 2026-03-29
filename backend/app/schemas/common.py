from pydantic import BaseModel, Field

MetadataValue = str | int | float | bool


class PaginatedResponse(BaseModel):
    total: int = Field(ge=0)
    skip: int = Field(ge=0)
    limit: int = Field(ge=1)
