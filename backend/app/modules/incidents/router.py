"""Endpoints de incidentes (emergencias)."""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_active_user, get_db
from app.modules.incidents.schemas import (
    CambioEstadoIncidente,
    EvidenciaCreate,
    EvidenciaOut,
    IncidenteCreate,
    IncidenteOut,
    RevisionCreate,
    RevisionOut,
)
from app.modules.incidents.service import IncidentService

router = APIRouter(prefix="/incidentes", tags=["Incidentes"])


@router.get("", response_model=list[IncidenteOut], summary="Listar incidentes")
def listar(
    estado: str | None = None,
    categoria: str | None = None,
    prioridad: str | None = None,
    skip: int = 0,
    limit: int = Query(50, le=200),
    db: Session = Depends(get_db),
    user=Depends(get_current_active_user),
):
    return IncidentService(db).listar(user, skip=skip, limit=limit, estado=estado, categoria=categoria, prioridad=prioridad)


@router.post("", response_model=IncidenteOut, status_code=201, summary="Reportar emergencia vehicular")
def crear(payload: IncidenteCreate, db: Session = Depends(get_db), user=Depends(get_current_active_user)):
    return IncidentService(db).crear(payload, user)


@router.get("/{incidente_id}", response_model=IncidenteOut, summary="Obtener incidente")
def obtener(incidente_id: int, db: Session = Depends(get_db), user=Depends(get_current_active_user)):
    return IncidentService(db).obtener(incidente_id, user)


@router.post("/{incidente_id}/estado", response_model=IncidenteOut, summary="Cambiar estado del incidente")
def cambiar_estado(
    incidente_id: int,
    payload: CambioEstadoIncidente,
    db: Session = Depends(get_db),
    user=Depends(get_current_active_user),
):
    return IncidentService(db).cambiar_estado(incidente_id, payload, user)


@router.post("/{incidente_id}/evidencias", response_model=EvidenciaOut, status_code=201, summary="Adjuntar evidencia")
def adjuntar_evidencia(
    incidente_id: int,
    payload: EvidenciaCreate,
    db: Session = Depends(get_db),
    user=Depends(get_current_active_user),
):
    inc = IncidentService(db).obtener(incidente_id, user)
    return IncidentService(db).repo.add_evidencia(inc.id, **payload.model_dump())


@router.post("/{incidente_id}/revision", response_model=RevisionOut, status_code=201, summary="Crear revisión manual")
def crear_revision(
    incidente_id: int,
    payload: RevisionCreate,
    db: Session = Depends(get_db),
    user=Depends(get_current_active_user),
):
    return IncidentService(db).crear_revision_manual(incidente_id, payload, user)
