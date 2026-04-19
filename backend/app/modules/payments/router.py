"""Endpoints de pagos y calificaciones."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_active_user, get_db
from app.core.permissions import require_roles
from app.modules.payments.schemas import (
    CalificacionCreate,
    CalificacionOut,
    PagoCreate,
    PagoEstado,
    PagoOut,
)
from app.modules.payments.service import PaymentService

router = APIRouter(prefix="/pagos", tags=["Pagos"])


@router.get("", response_model=list[PagoOut], summary="Listar pagos")
def listar(estado: str | None = None, db: Session = Depends(get_db), _=Depends(require_roles("Administrador", "Taller"))):
    return PaymentService(db).listar(estado=estado)


@router.post("", response_model=PagoOut, status_code=201, summary="Registrar pago")
def registrar(payload: PagoCreate, db: Session = Depends(get_db), actor=Depends(get_current_active_user)):
    return PaymentService(db).registrar_pago(payload, actor_id=actor.id)


@router.post("/{pago_id}/estado", response_model=PagoOut, summary="Cambiar estado del pago")
def cambiar_estado(pago_id: int, payload: PagoEstado, db: Session = Depends(get_db), actor=Depends(require_roles("Administrador", "Taller"))):
    return PaymentService(db).cambiar_estado(pago_id, payload, actor_id=actor.id)


@router.post("/calificaciones", response_model=CalificacionOut, status_code=201, summary="Calificar atención")
def calificar(payload: CalificacionCreate, db: Session = Depends(get_db), user=Depends(require_roles("Cliente"))):
    return PaymentService(db).registrar_calificacion(payload, cliente_id=user.id)
