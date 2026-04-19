"""Schemas de pagos, comisiones y calificaciones."""
from datetime import datetime

from pydantic import BaseModel, Field, field_validator

from app.modules.payments.model import ESTADOS_PAGO, METODOS_PAGO


class PagoCreate(BaseModel):
    asignacion_id: int
    monto: float = Field(..., ge=0)
    metodo: str
    referencia_externa: str | None = None

    @field_validator("metodo")
    @classmethod
    def metodo_v(cls, v):
        if v not in METODOS_PAGO:
            raise ValueError(f"Método inválido: {METODOS_PAGO}")
        return v


class PagoEstado(BaseModel):
    nuevo_estado: str

    @field_validator("nuevo_estado")
    @classmethod
    def est_v(cls, v):
        if v not in ESTADOS_PAGO:
            raise ValueError(f"Estado inválido: {ESTADOS_PAGO}")
        return v


class PagoOut(BaseModel):
    id: int
    asignacion_id: int
    monto: float
    metodo: str
    estado: str
    referencia_externa: str | None
    creado_en: datetime

    class Config:
        from_attributes = True


class ComisionOut(BaseModel):
    id: int
    asignacion_id: int
    porcentaje: float
    monto_plataforma: float
    monto_taller: float
    estado: str

    class Config:
        from_attributes = True


class CalificacionCreate(BaseModel):
    asignacion_id: int
    puntaje: int = Field(..., ge=1, le=5)
    comentario: str | None = None


class CalificacionOut(CalificacionCreate):
    id: int
    cliente_id: int
    creado_en: datetime

    class Config:
        from_attributes = True
