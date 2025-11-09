import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from models.incidents import IncidentSourceEnum, IncidentStatusEnum


class IncidentResponse(BaseModel):
    id: UUID
    description: str = Field(max_length=1024, min_length=1, description="The name of the author.")
    status: IncidentStatusEnum
    source: IncidentSourceEnum
    created_at: datetime.datetime
    updated_at: datetime.datetime

    model_config = ConfigDict(from_attributes=True)
