"""Modelos de pagos, comisiones y calificaciones."""
from sqlalchemy import CheckConstraint, ForeignKey, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, IdMixin, TimestampMixin

METODOS_PAGO = ("efectivo", "tarjeta", "transferencia", "qr", "billetera")
ESTADOS_PAGO = ("pendiente", "procesando", "pagado", "fallido", "reembolsado")


class Pago(Base, IdMixin, TimestampMixin):
    __tablename__ = "pagos"

    asignacion_id: Mapped[int] = mapped_column(ForeignKey("asignaciones.id", ondelete="CASCADE"), unique=True, nullable=False)
    monto: Mapped[float] = mapped_column(Numeric(12, 2), nullable=False)
    metodo: Mapped[str] = mapped_column(String(20), nullable=False)
    estado: Mapped[str] = mapped_column(String(20), nullable=False, default="pendiente")
    referencia_externa: Mapped[str | None] = mapped_column(String(120))

    asignacion = relationship("Asignacion", back_populates="pago")

    __table_args__ = (
        CheckConstraint(f"metodo IN {METODOS_PAGO}", name="ck_pago_metodo"),
        CheckConstraint(f"estado IN {ESTADOS_PAGO}", name="ck_pago_estado"),
        CheckConstraint("monto >= 0", name="ck_pago_monto_no_negativo"),
    )


class ComisionTaller(Base, IdMixin, TimestampMixin):
    __tablename__ = "comision_taller"

    asignacion_id: Mapped[int] = mapped_column(ForeignKey("asignaciones.id", ondelete="CASCADE"), unique=True, nullable=False)
    porcentaje: Mapped[float] = mapped_column(Numeric(5, 2), nullable=False, default=10.0)
    monto_plataforma: Mapped[float] = mapped_column(Numeric(12, 2), nullable=False, default=0)
    monto_taller: Mapped[float] = mapped_column(Numeric(12, 2), nullable=False, default=0)
    estado: Mapped[str] = mapped_column(String(20), default="pendiente")

    asignacion = relationship("Asignacion", back_populates="comision")


class Calificacion(Base, IdMixin, TimestampMixin):
    __tablename__ = "calificaciones"

    asignacion_id: Mapped[int] = mapped_column(ForeignKey("asignaciones.id", ondelete="CASCADE"), unique=True, nullable=False)
    cliente_id: Mapped[int] = mapped_column(ForeignKey("usuario.id"), nullable=False)
    puntaje: Mapped[int] = mapped_column(nullable=False)
    comentario: Mapped[str | None] = mapped_column(Text)

    asignacion = relationship("Asignacion", back_populates="calificacion")
    cliente = relationship("Usuario")

    __table_args__ = (CheckConstraint("puntaje BETWEEN 1 AND 5", name="ck_calificacion_puntaje"),)
