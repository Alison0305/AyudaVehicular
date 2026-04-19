"""Endpoints de comunicaciones."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_active_user, get_db
from app.modules.communications.schemas import ComunicacionCreate, ComunicacionOut
from app.modules.communications.service import CommunicationService

router = APIRouter(prefix="/comunicaciones", tags=["Comunicaciones"])


@router.get("", response_model=list[ComunicacionOut], summary="Mis mensajes/notificaciones")
def listar(
    solo_no_leidos: bool = False,
    db: Session = Depends(get_db),
    user=Depends(get_current_active_user),
):
    return CommunicationService(db).listar(user.id, solo_no_leidos=solo_no_leidos)


@router.post("", response_model=ComunicacionOut, status_code=201, summary="Enviar mensaje")
def crear(payload: ComunicacionCreate, db: Session = Depends(get_db), user=Depends(get_current_active_user)):
    return CommunicationService(db).crear(payload, remitente_id=user.id)


@router.post("/{comm_id}/leer", response_model=ComunicacionOut, summary="Marcar como leído")
def marcar_leido(comm_id: int, db: Session = Depends(get_db), user=Depends(get_current_active_user)):
    return CommunicationService(db).marcar_leido(comm_id, user.id)
