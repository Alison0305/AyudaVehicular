"""Schemas de vehículos."""
from datetime import datetime, date

from pydantic import BaseModel, Field, field_validator

COMBUSTIBLES_PERMITIDOS = {"gasolina", "diesel", "gas", "electrico", "hibrido"}


class VehiculoBase(BaseModel):
    placa: str = Field(..., min_length=4, max_length=15)
    marca: str = Field(..., max_length=60)
    modelo: str = Field(..., max_length=60)
    anio: int = Field(..., ge=1950)
    color: str | None = Field(None, max_length=40)
    combustible: str
    kilometraje: int | None = Field(None, ge=0)

    @field_validator("placa")
    @classmethod
    def upper_placa(cls, v: str) -> str:
        return v.upper().strip()

    @field_validator("combustible")
    @classmethod
    def valid_combustible(cls, v: str) -> str:
        v = v.lower().strip()
        if v not in COMBUSTIBLES_PERMITIDOS:
            raise ValueError(f"Combustible inválido. Permitidos: {sorted(COMBUSTIBLES_PERMITIDOS)}")
        return v

    @field_validator("anio")
    @classmethod
    def valid_anio(cls, v: int) -> int:
        if v > date.today().year + 1:
            raise ValueError("Año de vehículo no válido")
        return v


class VehiculoCreate(VehiculoBase):
    pass


class VehiculoUpdate(BaseModel):
    marca: str | None = None
    modelo: str | None = None
    anio: int | None = None
    color: str | None = None
    combustible: str | None = None
    kilometraje: int | None = None
    activo: bool | None = None


class VehiculoOut(VehiculoBase):
    id: int
    propietario_id: int
    activo: bool
    creado_en: datetime

    class Config:
        from_attributes = True
