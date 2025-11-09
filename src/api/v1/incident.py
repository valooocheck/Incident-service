import uuid

from fastapi import APIRouter, Depends, Response, status

from models.incidents import Incidents
from schemas.request.incident_requests import IncidentCreateRequest, IncidentUpdateRequest
from schemas.response.incident_response import IncidentResponse
from services.incidents import IncidentService, PaginationSortParams, get_incidents_service

router = APIRouter()


#
@router.get("", status_code=status.HTTP_200_OK)
async def get_incidents(
    filter_sort_pagination: PaginationSortParams = Depends(),
    service: IncidentService = Depends(get_incidents_service),
) -> list[IncidentResponse]:
    return [IncidentResponse.model_validate(record) for record in await service.get_all(filter_sort_pagination)]


@router.get("/{incident_uuid}", status_code=status.HTTP_200_OK)
async def get_incident(
    incident_uuid: uuid.UUID,
    service: IncidentService = Depends(get_incidents_service),
) -> IncidentResponse:
    record = await service.get_by_uuid(incident_uuid)
    return IncidentResponse.model_validate(record)


@router.post("", status_code=status.HTTP_201_CREATED)
async def create_incident(
    response: Response,
    incident: IncidentCreateRequest,
    service: IncidentService = Depends(get_incidents_service),
) -> IncidentResponse:
    new_record: Incidents = await service.add(incident)
    response.headers["Location"] = f"/incidents/{new_record.id}"
    return IncidentResponse.model_validate(new_record)


@router.patch("/{incident_uuid}", status_code=status.HTTP_200_OK)
async def update_incident(
    response: Response,
    data: IncidentUpdateRequest,
    incident_uuid: uuid.UUID,
    service: IncidentService = Depends(get_incidents_service),
) -> IncidentResponse:
    record = await service.update(incident_uuid, data)
    response.headers["Location"] = f"/incidents/{record.id}"
    return IncidentResponse.model_validate(record)


@router.delete("/{incident_uuid}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_genre(
    incident_uuid: uuid.UUID,
    service: IncidentService = Depends(get_incidents_service),
) -> None:
    await service.delete(incident_uuid)
