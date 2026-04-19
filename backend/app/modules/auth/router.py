"""Endpoints de autenticación."""
from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_active_user, get_db
from app.modules.auth.schemas import (
    AuthenticatedUser,
    LoginRequest,
    PasswordRecoveryRequest,
    PasswordResetRequest,
    TokenResponse,
)
from app.modules.auth.service import AuthService

router = APIRouter(prefix="/auth", tags=["Autenticación"])


@router.post("/login", response_model=TokenResponse, summary="Iniciar sesión y obtener JWT")
def login(payload: LoginRequest, request: Request, db: Session = Depends(get_db)):
    return AuthService(db).login(
        payload,
        ip=request.client.host if request.client else None,
        ua=request.headers.get("user-agent"),
    )


@router.post("/logout", summary="Cerrar sesión")
def logout(request: Request, db: Session = Depends(get_db), current=Depends(get_current_active_user)):
    AuthService(db).logout(
        user_id=current.id,
        ip=request.client.host if request.client else None,
        ua=request.headers.get("user-agent"),
    )
    return {"detail": "Sesión cerrada"}


@router.get("/me", response_model=AuthenticatedUser, summary="Información del usuario autenticado")
def me(current=Depends(get_current_active_user)):
    return AuthService.to_authenticated_user(current)


@router.post("/recuperar-password", summary="Solicitar recuperación de contraseña")
def recuperar_password(payload: PasswordRecoveryRequest, db: Session = Depends(get_db)):
    return AuthService(db).request_password_recovery(payload)


@router.post("/reset-password", summary="Restablecer contraseña con token")
def reset_password(payload: PasswordResetRequest, db: Session = Depends(get_db)):
    return AuthService(db).reset_password(payload)
