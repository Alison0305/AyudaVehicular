"""Endpoints de usuarios."""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.dependencies import get_db
from app.core.permissions import require_roles
from app.modules.users.schemas import (
    RegistroClienteRequest,
    UsuarioCreate,
    UsuarioOut,
    UsuarioUpdate,
)
from app.modules.users.service import UserService

router = APIRouter(prefix="/usuarios", tags=["Usuarios"])


@router.get("", response_model=list[UsuarioOut], summary="Listar usuarios")
def listar(
    q: str | None = None,
    rol_id: int | None = None,
    skip: int = 0,
    limit: int = Query(50, le=200),
    db: Session = Depends(get_db),
    _=Depends(require_roles("Administrador")),
):
    return UserService(db).listar(skip=skip, limit=limit, q=q, rol_id=rol_id)


@router.post("", response_model=UsuarioOut, status_code=201, summary="Crear usuario administrativo")
def crear(payload: UsuarioCreate, db: Session = Depends(get_db), actor=Depends(require_roles("Administrador"))):
    return UserService(db).crear(payload, actor_id=actor.id)


@router.post("/registro-cliente", response_model=UsuarioOut, status_code=201, summary="Auto-registro de cliente (público)")
def registro_cliente(payload: RegistroClienteRequest, db: Session = Depends(get_db)):
    return UserService(db).registrar_cliente(payload)


@router.get("/{user_id}", response_model=UsuarioOut, summary="Obtener usuario por id")
def obtener(user_id: int, db: Session = Depends(get_db), _=Depends(require_roles("Administrador"))):
    return UserService(db).obtener(user_id)


@router.put("/{user_id}", response_model=UsuarioOut, summary="Actualizar usuario")
def actualizar(
    user_id: int,
    payload: UsuarioUpdate,
    db: Session = Depends(get_db),
    actor=Depends(require_roles("Administrador")),
):
    return UserService(db).actualizar(user_id, payload, actor_id=actor.id)


@router.delete("/{user_id}", response_model=UsuarioOut, summary="Desactivar usuario")
def desactivar(user_id: int, db: Session = Depends(get_db), actor=Depends(require_roles("Administrador"))):
    return UserService(db).desactivar(user_id, actor_id=actor.id)
