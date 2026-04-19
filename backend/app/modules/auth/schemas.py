"""Schemas Pydantic del módulo de autenticación."""
from datetime import datetime

from pydantic import BaseModel, EmailStr, Field


class LoginRequest(BaseModel):
    username: str = Field(..., min_length=3, max_length=120, description="Username o email")
    password: str = Field(..., min_length=6, max_length=128)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in_minutes: int
    user: "AuthenticatedUser"


class AuthenticatedUser(BaseModel):
    id: int
    username: str
    email: EmailStr
    nombre_completo: str
    rol: str | None
    permisos: list[str] = []
    ultimo_login: datetime | None = None

    class Config:
        from_attributes = True


class PasswordRecoveryRequest(BaseModel):
    email: EmailStr


class PasswordResetRequest(BaseModel):
    token: str
    nueva_password: str = Field(..., min_length=8, max_length=128)


TokenResponse.model_rebuild()
