"""Reglas de negocio del módulo de usuarios."""
from sqlalchemy.orm import Session

from app.core.exceptions import ConflictError, NotFoundError
from app.core.security import hash_password
from app.modules.audit.service import AuditService
from app.modules.roles_permissions.repository import RoleRepository
from app.modules.users.repository import UserRepository
from app.modules.users.schemas import (
    RegistroClienteRequest,
    UsuarioCreate,
    UsuarioOut,
    UsuarioUpdate,
)


class UserService:
    def __init__(self, db: Session):
        self.db = db
        self.repo = UserRepository(db)
        self.roles = RoleRepository(db)
        self.audit = AuditService(db)

    def _to_out(self, u) -> UsuarioOut:
        return UsuarioOut(
            id=u.id,
            username=u.username,
            email=u.email,
            nombres=u.nombres,
            apellidos=u.apellidos,
            telefono=u.telefono,
            documento=u.documento,
            direccion=u.direccion,
            activo=u.activo,
            rol_id=u.rol_id,
            rol_nombre=u.rol.nombre if u.rol else None,
            creado_en=u.creado_en,
            ultimo_login=u.ultimo_login,
        )

    def listar(self, skip=0, limit=100, q=None, rol_id=None) -> list[UsuarioOut]:
        return [self._to_out(u) for u in self.repo.list(skip=skip, limit=limit, q=q, rol_id=rol_id)]

    def obtener(self, user_id: int) -> UsuarioOut:
        u = self.repo.get(user_id)
        if not u:
            raise NotFoundError("Usuario no encontrado")
        return self._to_out(u)

    def crear(self, payload: UsuarioCreate, actor_id: int | None = None) -> UsuarioOut:
        if self.repo.get_by_username(payload.username):
            raise ConflictError("El username ya está registrado")
        if self.repo.get_by_email(payload.email):
            raise ConflictError("El email ya está registrado")
        if payload.rol_id and not self.roles.get(payload.rol_id):
            raise NotFoundError("Rol no encontrado")

        u = self.repo.create(
            username=payload.username,
            email=payload.email,
            password_hash=hash_password(payload.password),
            nombres=payload.nombres,
            apellidos=payload.apellidos,
            telefono=payload.telefono,
            documento=payload.documento,
            direccion=payload.direccion,
            rol_id=payload.rol_id,
        )
        self.audit.log(
            usuario_id=actor_id,
            accion="CREAR_USUARIO",
            modulo="users",
            descripcion=f"Usuario creado: {u.username}",
        )
        return self._to_out(u)

    def registrar_cliente(self, payload: RegistroClienteRequest) -> UsuarioOut:
        rol_cliente = self.roles.get_by_name("Cliente")
        if not rol_cliente:
            raise NotFoundError("Rol Cliente no configurado")
        return self.crear(
            UsuarioCreate(
                username=payload.username,
                email=payload.email,
                password=payload.password,
                nombres=payload.nombres,
                apellidos=payload.apellidos,
                telefono=payload.telefono,
                documento=payload.documento,
                rol_id=rol_cliente.id,
            )
        )

    def actualizar(self, user_id: int, payload: UsuarioUpdate, actor_id: int | None = None) -> UsuarioOut:
        u = self.repo.get(user_id)
        if not u:
            raise NotFoundError("Usuario no encontrado")
        if payload.rol_id and not self.roles.get(payload.rol_id):
            raise NotFoundError("Rol no encontrado")
        u = self.repo.update(u, **payload.model_dump(exclude_unset=True))
        self.audit.log(
            usuario_id=actor_id,
            accion="ACTUALIZAR_USUARIO",
            modulo="users",
            descripcion=f"Usuario actualizado: {u.username}",
        )
        return self._to_out(u)

    def desactivar(self, user_id: int, actor_id: int | None = None) -> UsuarioOut:
        u = self.repo.get(user_id)
        if not u:
            raise NotFoundError("Usuario no encontrado")
        u = self.repo.deactivate(u)
        self.audit.log(
            usuario_id=actor_id,
            accion="DESACTIVAR_USUARIO",
            modulo="users",
            descripcion=f"Usuario desactivado: {u.username}",
        )
        return self._to_out(u)
