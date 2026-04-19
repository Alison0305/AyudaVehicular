"""Endpoints de bitácora."""
from datetime import datetime

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.dependencies import get_db
from app.core.permissions import require_roles
from app.modules.audit.schemas import BitacoraFilter, BitacoraOut
from app.modules.audit.service import AuditService

router = APIRouter(prefix="/bitacora", tags=["Bitácora"])


@router.get("", response_model=list[BitacoraOut], summary="Listar bitácora con filtros")
def listar(
    usuario_id: int | None = None,
    modulo: str | None = None,
    accion: str | None = None,
    desde: datetime | None = None,
    hasta: datetime | None = None,
    skip: int = 0,
    limit: int = Query(50, le=200),
    db: Session = Depends(get_db),
    _=Depends(require_roles("Administrador")),
):
    f = BitacoraFilter(usuario_id=usuario_id, modulo=modulo, accion=accion, desde=desde, hasta=hasta)
    return AuditService(db).listar(f, skip=skip, limit=limit)
