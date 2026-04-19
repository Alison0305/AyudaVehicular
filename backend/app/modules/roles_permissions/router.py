"""Endpoints de roles y permisos."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.dependencies import get_db
from app.core.permissions import require_roles
from app.modules.roles_permissions.schemas import (
    PermisoOut,
    RolCreate,
    RolOut,
    RolUpdate,
)
from app.modules.roles_permissions.service import RolePermissionService

router = APIRouter(prefix="/roles-permisos", tags=["Roles y Permisos"])


@router.get("/roles", response_model=list[RolOut], summary="Listar roles")
def listar_roles(db: Session = Depends(get_db), _=Depends(require_roles("Administrador"))):
    return RolePermissionService(db).listar_roles()


@router.post("/roles", response_model=RolOut, status_code=201, summary="Crear rol")
def crear_rol(payload: RolCreate, db: Session = Depends(get_db), actor=Depends(require_roles("Administrador"))):
    return RolePermissionService(db).crear_rol(payload, actor_id=actor.id)


@router.put("/roles/{rol_id}", response_model=RolOut, summary="Actualizar rol y sus permisos")
def actualizar_rol(
    rol_id: int,
    payload: RolUpdate,
    db: Session = Depends(get_db),
    actor=Depends(require_roles("Administrador")),
):
    return RolePermissionService(db).actualizar_rol(rol_id, payload, actor_id=actor.id)


@router.get("/permisos", response_model=list[PermisoOut], summary="Listar permisos disponibles")
def listar_permisos(
    modulo: str | None = None,
    db: Session = Depends(get_db),
    _=Depends(require_roles("Administrador")),
):
    return RolePermissionService(db).listar_permisos(modulo)
