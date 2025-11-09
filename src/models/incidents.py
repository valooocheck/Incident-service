import enum

from sqlalchemy import Text
from sqlalchemy.dialects.postgresql import ENUM
from sqlalchemy.orm import Mapped, mapped_column

from .base import Base
from .mixins import TimestampMixin, UUIDPrimaryKeyMixin


class IncidentSourceEnum(str, enum.Enum):
    """
    Источники инцидентов.

    Attributes:
        operator: Оператор.
        monitoring: Мониторинг.
        partner: Партнер.
    """

    operator = "operator"
    monitoring = "monitoring"
    partner = "partner"


class IncidentStatusEnum(str, enum.Enum):
    """
    Статус инцидента
    Attributes:
        pending: Ожидание.
        progress: В процессе.
        finished: Завершен.
        failed: Ошибка.
    """

    pending = "pending"
    progress = "progress"
    finished = "finished"
    failed = "failed"


class Incidents(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """
    Модель инцидента.
    Наследуемые атрибуты:
        id (uuid.UUID): Уникальный идентификатор инцидента. (UUIDPrimaryKeyMixin)
        created_at (datetime): Дата создания инцидента. (TimestampMixin)
        updated_at (datetime): Дата последнего обновления инцидента. (TimestampMixin)
        is_deleted (bool): Признак удаления инцидента. (Base)
    """

    source: Mapped[IncidentSourceEnum] = mapped_column(
        ENUM(IncidentSourceEnum, name="incident_source"),
        nullable=True,
        default=IncidentSourceEnum.operator,
    )
    status: Mapped[IncidentStatusEnum] = mapped_column(
        ENUM(IncidentStatusEnum, name="incident_status"),
        nullable=False,
        comment="Current status of the Incident",
        default=IncidentStatusEnum.pending,
        server_default=IncidentStatusEnum.pending.value,
    )
    description: Mapped[str] = mapped_column(
        Text,
        nullable=False,
        comment="Описание инцидента",
    )
