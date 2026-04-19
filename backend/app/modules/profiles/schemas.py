"""Schemas para el perfil personal."""
from pydantic import BaseModel, EmailStr, Field


class PerfilOut(BaseModel):
    id: int
    username: str
    email: EmailStr
    nombres: str
    apellidos: str
    telefono: str | None
    documento: str | None
    direccion: str | None
    rol: str | None
    permisos: list[str] = []

    class Config:
        from_attributes = True


class PerfilUpdate(BaseModel):
    nombres: str | None = Field(None, max_length=120)
    apellidos: str | None = Field(None, max_length=120)
    telefono: str | None = Field(None, max_length=30)
    direccion: str | None = Field(None, max_length=255)


class CambioPasswordRequest(BaseModel):
    password_actual: str = Field(..., min_length=6)
    nueva_password: str = Field(..., min_length=8, max_length=128)
