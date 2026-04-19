"""Modelos de incidentes (emergencias vehiculares), evidencias y revisiones."""
from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Float,
    ForeignKey,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, IdMixin, TimestampMixin

CATEGORIAS_INCIDENTE = (
    "mecanico",
    "electrico",
    "llanta",
    "bateria",
    "combustible",
    "accidente",
    "remolque",
    "otro",
)
PRIORIDADES = ("baja", "media", "alta", "critica")
ESTADOS_INCIDENTE = (
    "reportado",
    "en_revision",
    "asignado",
    "en_atencion",
    "resuelto",
    "cancelado",
)
CANALES_ORIGEN = ("web", "movil", "telefono", "whatsapp")


class Incidente(Base, IdMixin, TimestampMixin):
    __tablename__ = "incidente"

    vehiculo_id: Mapped[int] = mapped_column(ForeignKey("vehiculo.id", ondelete="CASCADE"), nullable=False)
    reportado_por_id: Mapped[int] = mapped_column(ForeignKey("usuario.id"), nullable=False)

    titulo: Mapped[str] = mapped_column(String(150), nullable=False)
    descripcion: Mapped[str | None] = mapped_column(Text)
    categoria: Mapped[str] = mapped_column(String(30), nullable=False, index=True)
    prioridad: Mapped[str] = mapped_column(String(20), nullable=False, default="media", index=True)
    estado: Mapped[str] = mapped_column(String(20), nullable=False, default="reportado", index=True)
    canal_origen: Mapped[str] = mapped_column(String(20), nullable=False, default="web")

    latitud: Mapped[float | None] = mapped_column(Float)
    longitud: Mapped[float | None] = mapped_column(Float)
    direccion_referencia: Mapped[str | None] = mapped_column(String(255))

    confianza_ia: Mapped[float | None] = mapped_column(Float)
    requiere_revision_manual: Mapped[bool] = mapped_column(Boolean, default=False)
    transcripcion_audio: Mapped[str | None] = mapped_column(Text)

    vehiculo = relationship("Vehiculo", back_populates="incidentes")
    reportado_por = relationship("Usuario", back_populates="incidentes_reportados")
    evidencias = relationship("Evidencia", back_populates="incidente", cascade="all, delete-orphan")
    historial = relationship(
        "HistorialIncidente",
        back_populates="incidente",
        cascade="all, delete-orphan",
        order_by="HistorialIncidente.id",
    )
    revision = relationship("RevisionIncidente", back_populates="incidente", uselist=False)
    asignacion = relationship("Asignacion", back_populates="incidente", uselist=False)

    __table_args__ = (
        CheckConstraint(f"categoria IN {CATEGORIAS_INCIDENTE}", name="ck_incidente_categoria"),
        CheckConstraint(f"prioridad IN {PRIORIDADES}", name="ck_incidente_prioridad"),
        CheckConstraint(f"estado IN {ESTADOS_INCIDENTE}", name="ck_incidente_estado"),
        CheckConstraint(f"canal_origen IN {CANALES_ORIGEN}", name="ck_incidente_canal"),
        CheckConstraint(
            "confianza_ia IS NULL OR (confianza_ia >= 0 AND confianza_ia <= 1)",
            name="ck_incidente_confianza_ia",
        ),
    )


class Evidencia(Base, IdMixin, TimestampMixin):
    __tablename__ = "evidencias"

    incidente_id: Mapped[int] = mapped_column(ForeignKey("incidente.id", ondelete="CASCADE"), nullable=False)
    tipo: Mapped[str] = mapped_column(String(20), nullable=False)
    url: Mapped[str] = mapped_column(String(500), nullable=False)
    descripcion: Mapped[str | None] = mapped_column(String(255))

    incidente = relationship("Incidente", back_populates="evidencias")

    __table_args__ = (
        CheckConstraint("tipo IN ('imagen','audio','video','texto','documento')", name="ck_evidencia_tipo"),
    )


class HistorialIncidente(Base, IdMixin, TimestampMixin):
    __tablename__ = "historial_incidente"

    incidente_id: Mapped[int] = mapped_column(ForeignKey("incidente.id", ondelete="CASCADE"), nullable=False)
    usuario_id: Mapped[int | None] = mapped_column(ForeignKey("usuario.id"))
    estado_anterior: Mapped[str | None] = mapped_column(String(20))
    estado_nuevo: Mapped[str] = mapped_column(String(20), nullable=False)
    comentario: Mapped[str | None] = mapped_column(Text)

    incidente = relationship("Incidente", back_populates="historial")
    usuario = relationship("Usuario")


class RevisionIncidente(Base, IdMixin, TimestampMixin):
    __tablename__ = "revision_incidente"

    incidente_id: Mapped[int] = mapped_column(ForeignKey("incidente.id", ondelete="CASCADE"), unique=True, nullable=False)
    revisor_id: Mapped[int | None] = mapped_column(ForeignKey("usuario.id"))
    motivo: Mapped[str] = mapped_column(String(255), nullable=False)
    decision: Mapped[str | None] = mapped_column(String(30))
    comentario: Mapped[str | None] = mapped_column(Text)
    cerrada: Mapped[bool] = mapped_column(Boolean, default=False)

    incidente = relationship("Incidente", back_populates="revision")
    revisor = relationship("Usuario")
