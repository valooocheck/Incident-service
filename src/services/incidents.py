from collections.abc import AsyncGenerator
from typing import Any

from fastapi import Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy import asc, desc, select
from sqlalchemy.ext.asyncio import AsyncSession

from db.session_manager import get_async_session
from models.incidents import Incidents, IncidentStatusEnum
from services.base import OrmService


class PaginationSortParams(BaseModel):
    """A class for work with pagination parameters."""

    sort: str = Field(default="-updated_at")

    page_size: int = Field(default=50, description="The number of items on the page.", ge=1)
    page_number: int = Field(default=1, description="The page number.", ge=1)
    status: IncidentStatusEnum | None = Field(
        default=None, description="Filter by incident status. If not provided, all statuses are included."
    )


class IncidentService(OrmService):
    def __init__(self, db_session, table_orm=Incidents):
        super().__init__(db_session, table_orm)

    async def get_all(self, filter_sort_pagination: PaginationSortParams) -> Any:
        """Get a list of items from the database."""

        if filter_sort_pagination.sort is not None and len(filter_sort_pagination.sort) > 1:
            order = (asc, desc)[filter_sort_pagination.sort.startswith("-")]
        if filter_sort_pagination.sort.startswith(("-", "+")):
            filter_sort_pagination.sort = filter_sort_pagination.sort[1:]
        if filter_sort_pagination.sort not in self.table.__dict__:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Sort field not found")
        offset = (filter_sort_pagination.page_number - 1) * filter_sort_pagination.page_size
        stmt = (
            select(self.table)
            .order_by(order(getattr(self.table, filter_sort_pagination.sort)))
            .offset(offset)
            .limit(filter_sort_pagination.page_size)
            .where(self.table.is_deleted == False)  # noqa
        )
        if filter_sort_pagination.status is not None:
            stmt = stmt.where(self.table.status == filter_sort_pagination.status)
        res = await self.db_session.execute(stmt)
        result_orm = res.unique().scalars().all()
        return result_orm


async def get_incidents_service(
    db_session: AsyncSession = Depends(get_async_session),
) -> AsyncGenerator[IncidentService, Any]:
    yield IncidentService(db_session)
