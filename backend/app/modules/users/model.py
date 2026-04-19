"""Modelo de usuarios del sistema."""
from datetime import datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, IdMixin, TimestampMixin


class Usuario(Base, IdMixin, TimestampMixin):
    __tablename__ = "usuario"

    username: Mapped[str] = mapped_column(String(60), unique=True, nullable=False, index=True)
    email: Mapped[str] = mapped_column(String(120), unique=True, nullable=False, index=True)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)

    nombres: Mapped[str] = mapped_column(String(120), nullable=False)
    apellidos: Mapped[str] = mapped_column(String(120), nullable=False)
    telefono: Mapped[str | None] = mapped_column(String(30))
    documento: Mapped[str | None] = mapped_column(String(30), index=True)
    direccion: Mapped[str | None] = mapped_column(String(255))

    activo: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    ultimo_login: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    rol_id: Mapped[int | None] = mapped_column(ForeignKey("rol.id"))
    rol = relationship("Rol", back_populates="usuarios", lazy="joined")

    vehiculos = relationship("Vehiculo", back_populates="propietario", cascade="all, delete-orphan")
    incidentes_reportados = relationship("Incidente", back_populates="reportado_por")
    tecnico = relationship("Tecnico", back_populates="usuario", uselist=False)
    bitacoras = relationship("Bitacora", back_populates="usuario")

    @property
    def nombre_completo(self) -> str:
        return f"{self.nombres} {self.apellidos}".strip()


class RecuperacionPassword(Base, IdMixin, TimestampMixin):
    __tablename__ = "recuperacion_password"

    usuario_id: Mapped[int] = mapped_column(ForeignKey("usuario.id", ondelete="CASCADE"), nullable=False)
    token: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    expira_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    usado: Mapped[bool] = mapped_column(Boolean, default=False)

    usuario = relationship("Usuario")
