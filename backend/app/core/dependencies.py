"""Dependencias compartidas: sesión de DB, usuario actual desde JWT."""
from typing import Generator

from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.exceptions import UnauthorizedError
from app.core.security import decode_token
from app.db.session import SessionLocal

oauth2_scheme = OAuth2PasswordBearer(tokenUrl=f"{settings.API_V1_PREFIX}/auth/login")


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
):
    """Resuelve el usuario autenticado a partir del JWT."""
    from app.modules.users.model import Usuario  # import diferido para evitar ciclos

    try:
        payload = decode_token(token)
        user_id = int(payload.get("sub"))
    except (ValueError, TypeError):
        raise UnauthorizedError("Token inválido")

    user = db.query(Usuario).filter(Usuario.id == user_id).first()
    if not user:
        raise UnauthorizedError("Usuario no encontrado")
    if not user.activo:
        raise UnauthorizedError("Usuario inactivo")
    return user


def get_current_active_user(current_user=Depends(get_current_user)):
    return current_user
