from typing import Any
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession


class OrmService:
    def __init__(self, db_session, table) -> None:
        self.db_session: AsyncSession = db_session
        self.table = table

    async def add(self, data):
        new_record = self.table(**data.model_dump())
        await new_record.save(self.db_session)
        return new_record

    async def delete(self, uuid: UUID):
        record = await self.get_by_uuid(uuid)
        await record.delete(self.db_session)
        return {"status": "OK"}

    async def get_by_uuid(self, uuid: UUID):
        record = await self.table.find_by_id(self.db_session, uuid)
        return record

    async def get_all(self) -> Any:
        """Get a list of items from the database."""
        records = await self.table.find_all(self.db_session)
        return records

    async def update(self, uuid: UUID, data):
        record = await self.get_by_uuid(uuid)
        await record.update(self.db_session, **data.model_dump(exclude_none=True))
        return record
