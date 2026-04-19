"""Endpoints del perfil del usuario autenticado."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_active_user, get_db
from app.modules.profiles.schemas import CambioPasswordRequest, PerfilOut, PerfilUpdate
from app.modules.profiles.service import ProfileService

router = APIRouter(prefix="/perfil", tags=["Perfil"])


@router.get("", response_model=PerfilOut, summary="Mi perfil")
def mi_perfil(db: Session = Depends(get_db), user=Depends(get_current_active_user)):
    return ProfileService(db).obtener(user)


@router.put("", response_model=PerfilOut, summary="Actualizar mi perfil")
def actualizar(
    payload: PerfilUpdate,
    db: Session = Depends(get_db),
    user=Depends(get_current_active_user),
):
    return ProfileService(db).actualizar(user, payload)


@router.post("/cambiar-password", summary="Cambiar contraseña")
def cambiar_password(
    payload: CambioPasswordRequest,
    db: Session = Depends(get_db),
    user=Depends(get_current_active_user),
):
    return ProfileService(db).cambiar_password(user, payload)
