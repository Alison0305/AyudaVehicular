"""Schemas del módulo de incidentes."""
from datetime import datetime

from pydantic import BaseModel, Field, field_validator

from app.modules.incidents.model import (
    CANALES_ORIGEN,
    CATEGORIAS_INCIDENTE,
    ESTADOS_INCIDENTE,
    PRIORIDADES,
)


class EvidenciaCreate(BaseModel):
    tipo: str = Field(..., description="imagen | audio | video | texto | documento")
    url: str
    descripcion: str | None = None


class EvidenciaOut(EvidenciaCreate):
    id: int
    incidente_id: int
    creado_en: datetime

    class Config:
        from_attributes = True


class IncidenteCreate(BaseModel):
    vehiculo_id: int
    titulo: str = Field(..., max_length=150)
    descripcion: str | None = None
    categoria: str
    prioridad: str = "media"
    canal_origen: str = "web"
    latitud: float | None = None
    longitud: float | None = None
    direccion_referencia: str | None = None
    transcripcion_audio: str | None = None
    confianza_ia: float | None = Field(None, ge=0, le=1)
    evidencias: list[EvidenciaCreate] = []

    @field_validator("categoria")
    @classmethod
    def cat_valida(cls, v):
        if v not in CATEGORIAS_INCIDENTE:
            raise ValueError(f"Categoría inválida: {CATEGORIAS_INCIDENTE}")
        return v

    @field_validator("prioridad")
    @classmethod
    def prio_valida(cls, v):
        if v not in PRIORIDADES:
            raise ValueError(f"Prioridad inválida: {PRIORIDADES}")
        return v

    @field_validator("canal_origen")
    @classmethod
    def canal_valido(cls, v):
        if v not in CANALES_ORIGEN:
            raise ValueError(f"Canal inválido: {CANALES_ORIGEN}")
        return v


class CambioEstadoIncidente(BaseModel):
    nuevo_estado: str
    comentario: str | None = None

    @field_validator("nuevo_estado")
    @classmethod
    def est_valido(cls, v):
        if v not in ESTADOS_INCIDENTE:
            raise ValueError(f"Estado inválido: {ESTADOS_INCIDENTE}")
        return v


class HistorialIncidenteOut(BaseModel):
    id: int
    estado_anterior: str | None
    estado_nuevo: str
    comentario: str | None
    usuario_id: int | None
    creado_en: datetime

    class Config:
        from_attributes = True


class RevisionCreate(BaseModel):
    motivo: str
    decision: str | None = None
    comentario: str | None = None


class RevisionOut(BaseModel):
    id: int
    incidente_id: int
    revisor_id: int | None
    motivo: str
    decision: str | None
    comentario: str | None
    cerrada: bool
    creado_en: datetime

    class Config:
        from_attributes = True


class IncidenteOut(BaseModel):
    id: int
    vehiculo_id: int
    reportado_por_id: int
    titulo: str
    descripcion: str | None
    categoria: str
    prioridad: str
    estado: str
    canal_origen: str
    latitud: float | None
    longitud: float | None
    direccion_referencia: str | None
    confianza_ia: float | None
    requiere_revision_manual: bool
    transcripcion_audio: str | None
    creado_en: datetime
    evidencias: list[EvidenciaOut] = []
    historial: list[HistorialIncidenteOut] = []

    class Config:
        from_attributes = True
