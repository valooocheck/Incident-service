import uuid
from datetime import datetime

from sqlalchemy import UUID, Integer, event
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.sql import func


class UUIDPrimaryKeyMixin:
    """
    Миксин для добавления поля id с типом UUID в модели.
    Attributes
        id (uuid.UUID): Уникальный идентификатор модели.
    """

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)


class SerialPrimaryKeyMixin:
    """
    Миксин для добавления поля id с типом Integer в модели с автоинкрементом.
    Attributes:
        id (int): Уникальный идентификатор модели.
    """

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)


class TimestampMixin:
    """
    Миксин для добавления полей created_at и updated_at в модели с поддержкой timezone.
    Attributes:
        created_at (datetime): Дата и время создания записи.
        updated_at (datetime | None): Дата и время последнего обновления записи.
    """

    created_at: Mapped[datetime] = mapped_column(server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime | None] = mapped_column(onupdate=func.now(), nullable=True)


@event.listens_for(TimestampMixin, "before_insert", propagate=True)
def receive_before_insert(mapper, connection, target):
    """
    Устанавливает значения для created_at и updated_at при создании записи.
    Args:
        mapper: SQLAlchemy mapper.
        connection: SQLAlchemy connection.
        target: Объект, который будет вставлен в базу данных.
    """
    target.created_at = func.now()
    target.updated_at = func.now()


@event.listens_for(TimestampMixin, "before_update", propagate=True)
def receive_before_update(mapper, connection, target):
    """
    Обновляет значение updated_at при изменении записи.
    Args:
        mapper: SQLAlchemy mapper.
        connection: SQLAlchemy connection.
        target: Объект, который будет обновлен в базе данных.
    """
    target.updated_at = func.now()
