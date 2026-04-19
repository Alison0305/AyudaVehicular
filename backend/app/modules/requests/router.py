"""Endpoints de solicitudes (asignaciones)."""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_active_user, get_db
from app.core.permissions import require_roles
from app.modules.requests.schemas import (
    AsignacionCreate,
    AsignacionOut,
    CambioEstadoAsignacion,
)
from app.modules.requests.service import RequestService

router = APIRouter(prefix="/solicitudes", tags=["Solicitudes"])


@router.get("", response_model=list[AsignacionOut], summary="Listar solicitudes")
def listar(
    estado: str | None = None,
    taller_id: int | None = None,
    tecnico_id: int | None = None,
    skip: int = 0,
    limit: int = Query(50, le=200),
    db: Session = Depends(get_db),
    _=Depends(get_current_active_user),
):
    return RequestService(db).listar(estado=estado, taller_id=taller_id, tecnico_id=tecnico_id, skip=skip, limit=limit)


@router.post("", response_model=AsignacionOut, status_code=201, summary="Crear asignación")
def crear(payload: AsignacionCreate, db: Session = Depends(get_db), actor=Depends(require_roles("Administrador", "Taller"))):
    return RequestService(db).crear(payload, actor_id=actor.id)


@router.get("/{asignacion_id}", response_model=AsignacionOut, summary="Detalle de solicitud")
def obtener(asignacion_id: int, db: Session = Depends(get_db), _=Depends(get_current_active_user)):
    return RequestService(db).obtener(asignacion_id)


@router.post("/{asignacion_id}/estado", response_model=AsignacionOut, summary="Cambiar estado de asignación")
def cambiar_estado(
    asignacion_id: int,
    payload: CambioEstadoAsignacion,
    db: Session = Depends(get_db),
    actor=Depends(require_roles("Administrador", "Taller", "Tecnico")),
):
    return RequestService(db).cambiar_estado(asignacion_id, payload, actor_id=actor.id)
