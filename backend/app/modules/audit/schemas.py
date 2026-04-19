"""Schemas de bitácora."""
from datetime import datetime

from pydantic import BaseModel


class BitacoraOut(BaseModel):
    id: int
    usuario_id: int | None
    accion: str
    modulo: str
    descripcion: str | None
    ip_origen: str | None
    user_agent: str | None
    creado_en: datetime

    class Config:
        from_attributes = True


class BitacoraFilter(BaseModel):
    usuario_id: int | None = None
    modulo: str | None = None
    accion: str | None = None
    desde: datetime | None = None
    hasta: datetime | None = None
