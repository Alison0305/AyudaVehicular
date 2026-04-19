"""Schemas Pydantic del módulo de usuarios."""
from datetime import datetime

from pydantic import BaseModel, EmailStr, Field


class UsuarioBase(BaseModel):
    username: str = Field(..., min_length=3, max_length=60)
    email: EmailStr
    nombres: str = Field(..., min_length=1, max_length=120)
    apellidos: str = Field(..., min_length=1, max_length=120)
    telefono: str | None = Field(None, max_length=30)
    documento: str | None = Field(None, max_length=30)
    direccion: str | None = Field(None, max_length=255)


class UsuarioCreate(UsuarioBase):
    password: str = Field(..., min_length=8, max_length=128)
    rol_id: int | None = None


class UsuarioUpdate(BaseModel):
    nombres: str | None = Field(None, max_length=120)
    apellidos: str | None = Field(None, max_length=120)
    telefono: str | None = Field(None, max_length=30)
    documento: str | None = Field(None, max_length=30)
    direccion: str | None = Field(None, max_length=255)
    rol_id: int | None = None
    activo: bool | None = None


class UsuarioOut(UsuarioBase):
    id: int
    activo: bool
    rol_id: int | None
    rol_nombre: str | None = None
    creado_en: datetime
    ultimo_login: datetime | None = None

    class Config:
        from_attributes = True


class RegistroClienteRequest(BaseModel):
    """Auto-registro público para clientes."""

    username: str = Field(..., min_length=3, max_length=60)
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=128)
    nombres: str
    apellidos: str
    telefono: str | None = None
    documento: str | None = None
