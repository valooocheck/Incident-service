import asyncio
import re
import uuid
from collections.abc import Sequence

from fastapi import HTTPException, status
from sqlalchemy import BOOLEAN, select
from sqlalchemy.exc import DataError, IntegrityError, SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import DeclarativeBase, Mapped, declared_attr, mapped_column

from core.logger import logger


class Base(DeclarativeBase):
    """
    Базовый класс для моделей SQLAlchemy.

    Содержит общую логику:
    - определение имени таблицы;
    - логирование ошибок;
    - базовые CRUD-методы: сохранение, обновление, удаление;
    - логическое удаление (soft delete) и восстановление;
    - массовое сохранение (bulk_save);
    - универсальные find-методы (по ID, все, первую запись).
    """

    is_deleted: Mapped[bool] = mapped_column(BOOLEAN, default=False, nullable=False)

    __name__: str

    @declared_attr
    def __tablename__(cls) -> str:
        """
        Генерирует имя таблицы на основе имени класса в snake_case.
        Например, для класса MyModel имя таблицы будет "my_models".
        Дополнительно, если имя таблицы не заканчивается на "s", то добавляется "s".
        """
        name = re.sub(r"(?<!^)(?=[A-Z])", "_", cls.__name__).lower()
        if not name.endswith("s"):
            name += "s"
        return name

    def log_error(self, action: str, ex: Exception):
        logger.error(f"Error during {action} for {self.__tablename__}: {ex}")

    @classmethod
    def log_class_error(cls, method_name: str, error: Exception):
        logger.error(f"Error in {cls.__name__}.{method_name}: {error}")

    @classmethod
    def _build_query(cls, where_conditions=None, include_deleted=False):
        conditions = []
        if where_conditions:
            conditions.extend(where_conditions)
        if not include_deleted:
            conditions.append(cls.is_deleted == False)  # noqa
        return conditions

    @classmethod
    async def find_all(
        cls, db_session: AsyncSession, where_conditions=None, limit=None, offset=None, include_deleted=False
    ):
        query = select(cls)
        conditions = cls._build_query(where_conditions, include_deleted)
        query = query.where(*conditions)
        if limit:
            query = query.limit(limit)
        if offset:
            query = query.offset(offset)
        result = await db_session.execute(query)
        return result.scalars().all()

    @classmethod
    async def find_first(cls, db_session: AsyncSession, where_conditions=None, include_deleted: bool = False):
        query = select(cls)
        conditions = cls._build_query(where_conditions, include_deleted)
        query = query.where(*conditions)
        result = await db_session.execute(query)
        return result.scalars().first()

    @classmethod
    async def find_by_id(cls, db_session: AsyncSession, record_id: uuid.UUID, include_deleted: bool = False):
        query = select(cls).where(cls.id == record_id)
        conditions = cls._build_query(include_deleted=include_deleted)
        query = query.where(*conditions)
        result = await db_session.execute(query)
        result = result.scalar_one_or_none()
        if not result:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Record not found") from None
        return result

    async def save(self, db_session: AsyncSession):
        """
        Сохраняет объект в базе данных.
        """
        try:
            db_session.add(self)
            await asyncio.shield(db_session.commit())
            await db_session.refresh(self)
        except IntegrityError as ex:
            await db_session.rollback()
            self.log_error("save", ex)
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Integrity error: {ex}. Check for duplicate entries or constraint violations.",
            ) from ex
        except DataError as ex:
            await db_session.rollback()
            self.log_error("save", ex)
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, detail=f"Data error: {ex}. Check data types and constraints."
            ) from ex
        except SQLAlchemyError as ex:
            await db_session.rollback()
            self.log_error("save", ex)
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=f"Database error: {ex}"
            ) from ex

    async def update(self, db_session: AsyncSession, **kwargs):
        """
        Обновляет атрибуты объекта на основе переданных аргументов.
        """
        try:
            for k, v in kwargs.items():
                if hasattr(self, k):
                    setattr(self, k, v)
                else:
                    raise ValueError(f"Атрибут {k} не существует в модели {self.__class__.__name__}")
            await db_session.commit()
            await db_session.refresh(self)
        except SQLAlchemyError as ex:
            await db_session.rollback()
            self.log_error("update", ex)
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=f"Error during update: {ex}"
            ) from ex

    async def delete(self, db_session: AsyncSession):
        """
        Выполняет мягкое удаление объекта (soft delete).
        """
        await self.soft_delete(db_session)

    async def soft_delete(self, db_session: AsyncSession):
        """
        Помечает запись как удалённую (is_deleted = True).
        """
        try:
            self.is_deleted = True
            await db_session.commit()
            await db_session.refresh(self)
        except SQLAlchemyError as ex:
            await db_session.rollback()
            self.log_error("soft_delete", ex)
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=f"Error during soft delete: {ex}"
            ) from ex

    async def hard_delete(self, db_session: AsyncSession):
        """
        Полностью удаляет объект из базы данных.
        """
        try:
            await db_session.delete(self)
            await db_session.commit()
        except SQLAlchemyError as ex:
            await db_session.rollback()
            self.log_error("hard_delete", ex)
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=f"Error during hard delete: {ex}"
            ) from ex

    async def restore(self, db_session: AsyncSession):
        """
        Восстанавливает мягко удалённую запись (is_deleted = False).
        """
        try:
            self.is_deleted = False
            await db_session.commit()
            await db_session.refresh(self)
        except SQLAlchemyError as ex:
            await db_session.rollback()
            self.log_error("restore", ex)
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=f"Error during restore: {ex}"
            ) from ex

    @classmethod
    async def bulk_save(cls, objects: Sequence["Base"], db_session: AsyncSession):
        """
        Массово сохраняет список объектов в базу данных.
        """
        if not all(isinstance(obj, cls) for obj in objects):
            raise ValueError(f"All objects must be instances of {cls.__name__}")
        try:
            db_session.add_all(objects)
            await asyncio.shield(db_session.commit())
            for obj in objects:
                try:
                    await db_session.refresh(obj)
                except SQLAlchemyError as refresh_ex:
                    cls.log_class_error("bulk_save (refresh)", refresh_ex)
                    logger.warning(f"Failed to refresh object {obj.id if hasattr(obj, 'id') else obj}: {refresh_ex}")
        except IntegrityError as ex:
            await db_session.rollback()
            cls.log_class_error("bulk_save", ex)
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT, detail=f"Integrity error during bulk save: {ex}"
            ) from ex
        except DataError as ex:
            await db_session.rollback()
            cls.log_class_error("bulk_save", ex)
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, detail=f"Data error during bulk save: {ex}"
            ) from ex
        except SQLAlchemyError as ex:
            await db_session.rollback()
            cls.log_class_error("bulk_save", ex)
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=f"Database error during bulk save: {ex}"
            ) from ex
