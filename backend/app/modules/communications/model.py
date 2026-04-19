"""Modelos de comunicación: mensajes y notificaciones."""
from sqlalchemy import Boolean, CheckConstraint, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, IdMixin, TimestampMixin

TIPOS_COMUNICACION = ("mensaje", "notificacion", "cambio_estado", "alerta")
ESTADOS_COMUNICACION = ("enviado", "entregado", "leido", "fallido")


class Comunicacion(Base, IdMixin, TimestampMixin):
    __tablename__ = "comunicacion"

    asignacion_id: Mapped[int | None] = mapped_column(ForeignKey("asignaciones.id", ondelete="SET NULL"))
    incidente_id: Mapped[int | None] = mapped_column(ForeignKey("incidente.id", ondelete="SET NULL"))

    remitente_id: Mapped[int | None] = mapped_column(ForeignKey("usuario.id"))
    destinatario_id: Mapped[int | None] = mapped_column(ForeignKey("usuario.id"))

    tipo: Mapped[str] = mapped_column(String(20), nullable=False)
    estado: Mapped[str] = mapped_column(String(20), nullable=False, default="enviado")
    asunto: Mapped[str | None] = mapped_column(String(150))
    mensaje: Mapped[str] = mapped_column(Text, nullable=False)
    leido: Mapped[bool] = mapped_column(Boolean, default=False)

    remitente = relationship("Usuario", foreign_keys=[remitente_id])
    destinatario = relationship("Usuario", foreign_keys=[destinatario_id])

    __table_args__ = (
        CheckConstraint(f"tipo IN {TIPOS_COMUNICACION}", name="ck_comunicacion_tipo"),
        CheckConstraint(f"estado IN {ESTADOS_COMUNICACION}", name="ck_comunicacion_estado"),
    )
