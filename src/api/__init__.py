from fastapi import APIRouter

from api.v1 import incident

router = APIRouter(prefix="/api/v1")

router.include_router(incident.router, prefix="/incidents", tags=["Incident"])
