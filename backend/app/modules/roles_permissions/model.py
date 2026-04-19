"""Modelos de roles, permisos y su asociación."""
from sqlalchemy import Column, ForeignKey, String, Table, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, IdMixin, TimestampMixin

rol_permiso = Table(
    "rol_permiso",
    Base.metadata,
    Column("rol_id", ForeignKey("rol.id", ondelete="CASCADE"), primary_key=True),
    Column("permiso_id", ForeignKey("permiso.id", ondelete="CASCADE"), primary_key=True),
)


class Rol(Base, IdMixin, TimestampMixin):
    __tablename__ = "rol"

    nombre: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    descripcion: Mapped[str | None] = mapped_column(String(255))

    permisos: Mapped[list["Permiso"]] = relationship(
        secondary=rol_permiso, back_populates="roles", lazy="selectin"
    )
    usuarios: Mapped[list["Usuario"]] = relationship(back_populates="rol")  # type: ignore[name-defined]

    __table_args__ = (UniqueConstraint("nombre", name="uq_rol_nombre"),)


class Permiso(Base, IdMixin, TimestampMixin):
    __tablename__ = "permiso"

    codigo: Mapped[str] = mapped_column(String(80), unique=True, nullable=False)
    descripcion: Mapped[str | None] = mapped_column(String(255))
    modulo: Mapped[str | None] = mapped_column(String(50))

    roles: Mapped[list[Rol]] = relationship(secondary=rol_permiso, back_populates="permisos")
