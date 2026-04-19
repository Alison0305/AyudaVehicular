"""Schemas para el motor de asignación inteligente."""
from pydantic import BaseModel


class PropuestaAsignacion(BaseModel):
    taller_id: int
    taller_nombre: str
    tecnico_id: int | None
    tecnico_nombre: str | None
    distancia_km: float | None
    score: float
    tiempo_estimado_min: int | None
    motivo: str
