"""Schemas para asignaciones (solicitudes)."""
from datetime import datetime

from pydantic import BaseModel, Field, field_validator

from app.modules.requests.model import ESTADOS_ASIGNACION, MODOS_ASIGNACION


class AsignacionCreate(BaseModel):
    incidente_id: int
    taller_id: int
    tecnico_id: int | None = None
    modo: str = "manual"
    score_asignacion: float | None = None
    tiempo_estimado_min: int | None = None
    distancia_km: float | None = None

    @field_validator("modo")
    @classmethod
    def modo_v(cls, v):
        if v not in MODOS_ASIGNACION:
            raise ValueError(f"Modo inválido: {MODOS_ASIGNACION}")
        return v


class CambioEstadoAsignacion(BaseModel):
    nuevo_estado: str
    comentario: str | None = None
    motivo_rechazo: str | None = None

    @field_validator("nuevo_estado")
    @classmethod
    def est_v(cls, v):
        if v not in ESTADOS_ASIGNACION:
            raise ValueError(f"Estado inválido: {ESTADOS_ASIGNACION}")
        return v


class HistorialAsignacionOut(BaseModel):
    id: int
    estado_anterior: str | None
    estado_nuevo: str
    comentario: str | None
    creado_en: datetime

    class Config:
        from_attributes = True


class AsignacionOut(BaseModel):
    id: int
    incidente_id: int
    taller_id: int
    tecnico_id: int | None
    estado: str
    modo: str
    score_asignacion: float | None
    tiempo_estimado_min: int | None
    distancia_km: float | None
    aceptada_en: datetime | None
    iniciada_en: datetime | None
    completada_en: datetime | None
    motivo_rechazo: str | None
    creado_en: datetime
    historial: list[HistorialAsignacionOut] = []

    class Config:
        from_attributes = True
