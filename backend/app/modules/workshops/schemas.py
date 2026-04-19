"""Schemas para talleres, técnicos y servicios."""
from datetime import datetime

from pydantic import BaseModel, EmailStr, Field, field_validator

from app.modules.workshops.model import DISPONIBILIDAD_TECNICO, ESTADO_OPERATIVO_TALLER


class TallerBase(BaseModel):
    nombre: str = Field(..., max_length=150)
    razon_social: str | None = None
    nit: str | None = None
    email: EmailStr
    telefono: str | None = None
    direccion: str | None = None
    latitud: float | None = None
    longitud: float | None = None
    radio_cobertura_km: float = 10.0
    estado_operativo: str = "activo"
    horario: str | None = None

    @field_validator("estado_operativo")
    @classmethod
    def valid_estado(cls, v: str) -> str:
        if v not in ESTADO_OPERATIVO_TALLER:
            raise ValueError(f"Estado operativo inválido: {ESTADO_OPERATIVO_TALLER}")
        return v


class TallerCreate(TallerBase):
    password: str = Field(..., min_length=8)


class TallerUpdate(BaseModel):
    nombre: str | None = None
    razon_social: str | None = None
    nit: str | None = None
    telefono: str | None = None
    direccion: str | None = None
    latitud: float | None = None
    longitud: float | None = None
    radio_cobertura_km: float | None = None
    estado_operativo: str | None = None
    horario: str | None = None


class TallerOut(TallerBase):
    id: int
    creado_en: datetime

    class Config:
        from_attributes = True


class TecnicoBase(BaseModel):
    usuario_id: int
    taller_id: int
    especialidad: str | None = None
    experiencia_anios: int = 0
    disponibilidad: str = "disponible"

    @field_validator("disponibilidad")
    @classmethod
    def valid_disp(cls, v: str) -> str:
        if v not in DISPONIBILIDAD_TECNICO:
            raise ValueError(f"Disponibilidad inválida: {DISPONIBILIDAD_TECNICO}")
        return v


class TecnicoCreate(TecnicoBase):
    pass


class TecnicoUpdate(BaseModel):
    especialidad: str | None = None
    experiencia_anios: int | None = None
    disponibilidad: str | None = None


class TecnicoOut(TecnicoBase):
    id: int
    calificacion_promedio: float

    class Config:
        from_attributes = True


class TallerServicioBase(BaseModel):
    nombre: str
    descripcion: str | None = None
    precio_referencia: float | None = None
    categoria: str | None = None


class TallerServicioCreate(TallerServicioBase):
    pass


class TallerServicioOut(TallerServicioBase):
    id: int
    taller_id: int

    class Config:
        from_attributes = True
