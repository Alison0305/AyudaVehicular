"""Endpoints del motor de asignación inteligente."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.dependencies import get_db
from app.core.permissions import require_roles
from app.modules.intelligent_assignment.schemas import PropuestaAsignacion
from app.modules.intelligent_assignment.service import AssignmentService

router = APIRouter(prefix="/asignacion-inteligente", tags=["Asignación Inteligente"])


@router.get(
    "/incidente/{incidente_id}",
    response_model=list[PropuestaAsignacion],
    summary="Proponer talleres y técnicos para un incidente",
)
def proponer(
    incidente_id: int,
    top: int = 3,
    db: Session = Depends(get_db),
    _=Depends(require_roles("Administrador", "Taller")),
):
    return AssignmentService(db).proponer(incidente_id, top=top)
