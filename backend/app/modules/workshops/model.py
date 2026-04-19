"""Modelos de talleres, técnicos, servicios y métricas."""
from sqlalchemy import (
    CheckConstraint,
    Float,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, IdMixin, TimestampMixin

ESTADO_OPERATIVO_TALLER = ("activo", "inactivo", "suspendido")
DISPONIBILIDAD_TECNICO = ("disponible", "ocupado", "fuera_servicio")


class Taller(Base, IdMixin, TimestampMixin):
    __tablename__ = "talleres"

    nombre: Mapped[str] = mapped_column(String(150), nullable=False)
    razon_social: Mapped[str | None] = mapped_column(String(150))
    nit: Mapped[str | None] = mapped_column(String(30), unique=True)
    email: Mapped[str] = mapped_column(String(120), unique=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    telefono: Mapped[str | None] = mapped_column(String(30))
    direccion: Mapped[str | None] = mapped_column(String(255))

    latitud: Mapped[float | None] = mapped_column(Float)
    longitud: Mapped[float | None] = mapped_column(Float)
    radio_cobertura_km: Mapped[float] = mapped_column(Float, default=10.0)

    estado_operativo: Mapped[str] = mapped_column(String(20), default="activo", nullable=False)
    horario: Mapped[str | None] = mapped_column(String(120))

    tecnicos = relationship("Tecnico", back_populates="taller", cascade="all, delete-orphan")
    servicios = relationship("TallerServicio", back_populates="taller", cascade="all, delete-orphan")
    asignaciones = relationship("Asignacion", back_populates="taller")
    metricas = relationship("MetricasTaller", back_populates="taller", uselist=False)

    __table_args__ = (
        CheckConstraint(
            f"estado_operativo IN {ESTADO_OPERATIVO_TALLER}",
            name="ck_taller_estado_operativo",
        ),
    )


class Tecnico(Base, IdMixin, TimestampMixin):
    __tablename__ = "tecnicos"

    usuario_id: Mapped[int] = mapped_column(ForeignKey("usuario.id", ondelete="CASCADE"), unique=True, nullable=False)
    taller_id: Mapped[int] = mapped_column(ForeignKey("talleres.id", ondelete="CASCADE"), nullable=False)

    especialidad: Mapped[str | None] = mapped_column(String(120))
    experiencia_anios: Mapped[int] = mapped_column(Integer, default=0)
    disponibilidad: Mapped[str] = mapped_column(String(20), default="disponible", nullable=False)
    calificacion_promedio: Mapped[float] = mapped_column(Float, default=0.0)

    usuario = relationship("Usuario", back_populates="tecnico")
    taller = relationship("Taller", back_populates="tecnicos")
    asignaciones = relationship("Asignacion", back_populates="tecnico")

    __table_args__ = (
        CheckConstraint(
            f"disponibilidad IN {DISPONIBILIDAD_TECNICO}",
            name="ck_tecnico_disponibilidad",
        ),
    )


class TallerServicio(Base, IdMixin, TimestampMixin):
    __tablename__ = "taller_servicio"

    taller_id: Mapped[int] = mapped_column(ForeignKey("talleres.id", ondelete="CASCADE"), nullable=False)
    nombre: Mapped[str] = mapped_column(String(120), nullable=False)
    descripcion: Mapped[str | None] = mapped_column(Text)
    precio_referencia: Mapped[float | None] = mapped_column(Numeric(12, 2))
    categoria: Mapped[str | None] = mapped_column(String(60))

    taller = relationship("Taller", back_populates="servicios")

    __table_args__ = (UniqueConstraint("taller_id", "nombre", name="uq_taller_servicio"),)


class MetricasTaller(Base, IdMixin, TimestampMixin):
    __tablename__ = "metricas_taller"

    taller_id: Mapped[int] = mapped_column(ForeignKey("talleres.id", ondelete="CASCADE"), unique=True, nullable=False)
    total_asignaciones: Mapped[int] = mapped_column(Integer, default=0)
    asignaciones_completadas: Mapped[int] = mapped_column(Integer, default=0)
    tiempo_promedio_respuesta_min: Mapped[float] = mapped_column(Float, default=0.0)
    calificacion_promedio: Mapped[float] = mapped_column(Float, default=0.0)
    ingresos_totales: Mapped[float] = mapped_column(Numeric(14, 2), default=0)

    taller = relationship("Taller", back_populates="metricas")
