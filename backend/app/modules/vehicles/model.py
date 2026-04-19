"""Modelo de vehículos asociados a clientes."""
from sqlalchemy import Boolean, CheckConstraint, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, IdMixin, TimestampMixin

COMBUSTIBLES = ("gasolina", "diesel", "gas", "electrico", "hibrido")


class Vehiculo(Base, IdMixin, TimestampMixin):
    __tablename__ = "vehiculo"

    propietario_id: Mapped[int] = mapped_column(ForeignKey("usuario.id", ondelete="CASCADE"), nullable=False)
    placa: Mapped[str] = mapped_column(String(15), unique=True, nullable=False, index=True)
    marca: Mapped[str] = mapped_column(String(60), nullable=False)
    modelo: Mapped[str] = mapped_column(String(60), nullable=False)
    anio: Mapped[int] = mapped_column(Integer, nullable=False)
    color: Mapped[str | None] = mapped_column(String(40))
    combustible: Mapped[str] = mapped_column(String(20), nullable=False)
    kilometraje: Mapped[int | None] = mapped_column(Integer)
    activo: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    propietario = relationship("Usuario", back_populates="vehiculos")
    incidentes = relationship("Incidente", back_populates="vehiculo", cascade="all, delete-orphan")

    __table_args__ = (
        CheckConstraint("anio >= 1950 AND anio <= 2100", name="ck_vehiculo_anio_valido"),
        CheckConstraint(f"combustible IN {COMBUSTIBLES}", name="ck_vehiculo_combustible"),
    )
