"""Declarative base + import central de modelos para Alembic."""
from datetime import datetime

from sqlalchemy import DateTime, Integer
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy.sql import func


class Base(DeclarativeBase):
    """Base declarativa común."""


class TimestampMixin:
    creado_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    actualizado_en: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )


class IdMixin:
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)


def import_all_models() -> None:
    """Importa todos los modelos para que Alembic los detecte."""
    from app.modules.roles_permissions import model as _rp  # noqa: F401
    from app.modules.users import model as _u  # noqa: F401
    from app.modules.audit import model as _a  # noqa: F401
    from app.modules.workshops import model as _w  # noqa: F401
    from app.modules.vehicles import model as _v  # noqa: F401
    from app.modules.incidents import model as _i  # noqa: F401
    from app.modules.requests import model as _r  # noqa: F401
    from app.modules.communications import model as _c  # noqa: F401
    from app.modules.payments import model as _p  # noqa: F401
    from app.modules.auth import model as _au  # noqa: F401
