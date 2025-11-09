from pydantic import BaseModel, Field

from models.incidents import IncidentSourceEnum, IncidentStatusEnum


class IncidentCreateRequest(BaseModel):
    description: str = Field(max_length=1024, min_length=1)
    status: IncidentStatusEnum = Field(
        description="Статус инцидента (выберите из списка).", default=IncidentStatusEnum.pending
    )
    source: IncidentSourceEnum = Field(description="Источник инцидента (выберите из списка).")


class IncidentUpdateRequest(BaseModel):
    description: str = Field(max_length=1024, min_length=1, default=None)
    status: IncidentStatusEnum = Field(description="Статус инцидента (выберите из списка).", default=None)
    source: IncidentSourceEnum = Field(description="Источник инцидента (выберите из списка).", default=None)
