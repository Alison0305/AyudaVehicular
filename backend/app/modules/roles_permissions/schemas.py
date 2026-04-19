"""Schemas de roles y permisos."""
from pydantic import BaseModel, Field


class PermisoBase(BaseModel):
    codigo: str = Field(..., max_length=80)
    descripcion: str | None = None
    modulo: str | None = None


class PermisoOut(PermisoBase):
    id: int

    class Config:
        from_attributes = True


class RolBase(BaseModel):
    nombre: str = Field(..., max_length=50)
    descripcion: str | None = None


class RolCreate(RolBase):
    permisos_ids: list[int] = []


class RolUpdate(BaseModel):
    nombre: str | None = None
    descripcion: str | None = None
    permisos_ids: list[int] | None = None


class RolOut(RolBase):
    id: int
    permisos: list[PermisoOut] = []

    class Config:
        from_attributes = True
