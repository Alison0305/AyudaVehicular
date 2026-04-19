"""Reglas de negocio para roles y permisos."""
from sqlalchemy.orm import Session

from app.core.exceptions import ConflictError, NotFoundError
from app.modules.audit.service import AuditService
from app.modules.roles_permissions.repository import PermissionRepository, RoleRepository
from app.modules.roles_permissions.schemas import RolCreate, RolOut, RolUpdate


class RolePermissionService:
    def __init__(self, db: Session):
        self.db = db
        self.roles = RoleRepository(db)
        self.perms = PermissionRepository(db)
        self.audit = AuditService(db)

    def listar_roles(self) -> list[RolOut]:
        return [RolOut.model_validate(r) for r in self.roles.list()]

    def listar_permisos(self, modulo: str | None = None):
        return self.perms.list(modulo=modulo)

    def crear_rol(self, payload: RolCreate, actor_id: int | None = None) -> RolOut:
        if self.roles.get_by_name(payload.nombre):
            raise ConflictError("Ya existe un rol con ese nombre")
        permisos = self.perms.get_by_ids(payload.permisos_ids)
        rol = self.roles.create(payload.nombre, payload.descripcion, permisos)
        self.audit.log(
            usuario_id=actor_id,
            accion="CREAR_ROL",
            modulo="roles_permissions",
            descripcion=f"Rol {rol.nombre} creado con {len(permisos)} permisos",
        )
        return RolOut.model_validate(rol)

    def actualizar_rol(self, rol_id: int, payload: RolUpdate, actor_id: int | None = None) -> RolOut:
        rol = self.roles.get(rol_id)
        if not rol:
            raise NotFoundError("Rol no encontrado")
        permisos = (
            self.perms.get_by_ids(payload.permisos_ids) if payload.permisos_ids is not None else None
        )
        rol = self.roles.update(
            rol,
            nombre=payload.nombre,
            descripcion=payload.descripcion,
            permisos=permisos,
        )
        self.audit.log(
            usuario_id=actor_id,
            accion="ACTUALIZAR_ROL",
            modulo="roles_permissions",
            descripcion=f"Rol {rol.nombre} actualizado",
        )
        return RolOut.model_validate(rol)
