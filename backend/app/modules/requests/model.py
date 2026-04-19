"""Modelos de asignaciones de talleres/técnicos a incidentes."""
from datetime import datetime

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    Float,
    ForeignKey,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, IdMixin, TimestampMixin

ESTADOS_ASIGNACION = (
    "propuesta",
    "pendiente",
    "aceptada",
    "rechazada",
    "en_camino",
    "en_sitio",
    "completada",
    "cancelada",
)
MODOS_ASIGNACION = ("automatica", "manual", "redirigida")


class Asignacion(Base, IdMixin, TimestampMixin):
    __tablename__ = "asignaciones"

    incidente_id: Mapped[int] = mapped_column(ForeignKey("incidente.id", ondelete="CASCADE"), unique=True, nullable=False)
    taller_id: Mapped[int] = mapped_column(ForeignKey("talleres.id"), nullable=False)
    tecnico_id: Mapped[int | None] = mapped_column(ForeignKey("tecnicos.id"))

    estado: Mapped[str] = mapped_column(String(20), nullable=False, default="propuesta", index=True)
    modo: Mapped[str] = mapped_column(String(20), nullable=False, default="automatica")
    score_asignacion: Mapped[float | None] = mapped_column(Float)

    tiempo_estimado_min: Mapped[int | None] = mapped_column()
    distancia_km: Mapped[float | None] = mapped_column(Float)

    aceptada_en: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    iniciada_en: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    completada_en: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    motivo_rechazo: Mapped[str | None] = mapped_column(Text)

    incidente = relationship("Incidente", back_populates="asignacion")
    taller = relationship("Taller", back_populates="asignaciones")
    tecnico = relationship("Tecnico", back_populates="asignaciones")
    historial = relationship(
        "HistorialAsignacion",
        back_populates="asignacion",
        cascade="all, delete-orphan",
        order_by="HistorialAsignacion.id",
    )
    pago = relationship("Pago", back_populates="asignacion", uselist=False)
    comision = relationship("ComisionTaller", back_populates="asignacion", uselist=False)
    calificacion = relationship("Calificacion", back_populates="asignacion", uselist=False)

    __table_args__ = (
        CheckConstraint(f"estado IN {ESTADOS_ASIGNACION}", name="ck_asignacion_estado"),
        CheckConstraint(f"modo IN {MODOS_ASIGNACION}", name="ck_asignacion_modo"),
    )


class HistorialAsignacion(Base, IdMixin, TimestampMixin):
    __tablename__ = "historial_asignacion"

    asignacion_id: Mapped[int] = mapped_column(ForeignKey("asignaciones.id", ondelete="CASCADE"), nullable=False)
    usuario_id: Mapped[int | None] = mapped_column(ForeignKey("usuario.id"))
    estado_anterior: Mapped[str | None] = mapped_column(String(20))
    estado_nuevo: Mapped[str] = mapped_column(String(20), nullable=False)
    comentario: Mapped[str | None] = mapped_column(Text)

    asignacion = relationship("Asignacion", back_populates="historial")
    usuario = relationship("Usuario")
