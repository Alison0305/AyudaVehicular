"""Schemas de comunicaciones."""
from datetime import datetime

from pydantic import BaseModel, Field, field_validator

from app.modules.communications.model import ESTADOS_COMUNICACION, TIPOS_COMUNICACION


class ComunicacionCreate(BaseModel):
    destinatario_id: int | None = None
    asignacion_id: int | None = None
    incidente_id: int | None = None
    tipo: str = "mensaje"
    asunto: str | None = Field(None, max_length=150)
    mensaje: str

    @field_validator("tipo")
    @classmethod
    def tipo_v(cls, v):
        if v not in TIPOS_COMUNICACION:
            raise ValueError(f"Tipo inválido: {TIPOS_COMUNICACION}")
        return v


class ComunicacionOut(BaseModel):
    id: int
    remitente_id: int | None
    destinatario_id: int | None
    asignacion_id: int | None
    incidente_id: int | None
    tipo: str
    estado: str
    asunto: str | None
    mensaje: str
    leido: bool
    creado_en: datetime

    class Config:
        from_attributes = True
