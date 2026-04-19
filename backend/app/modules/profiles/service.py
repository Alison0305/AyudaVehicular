"""Servicio del perfil del usuario autenticado."""
from sqlalchemy.orm import Session

from app.core.exceptions import BusinessRuleError
from app.core.security import hash_password, verify_password
from app.modules.audit.service import AuditService
from app.modules.profiles.schemas import CambioPasswordRequest, PerfilOut, PerfilUpdate
from app.modules.users.repository import UserRepository


class ProfileService:
    def __init__(self, db: Session):
        self.db = db
        self.repo = UserRepository(db)
        self.audit = AuditService(db)

    def obtener(self, user) -> PerfilOut:
        return PerfilOut(
            id=user.id,
            username=user.username,
            email=user.email,
            nombres=user.nombres,
            apellidos=user.apellidos,
            telefono=user.telefono,
            documento=user.documento,
            direccion=user.direccion,
            rol=user.rol.nombre if user.rol else None,
            permisos=sorted({p.codigo for p in user.rol.permisos}) if user.rol else [],
        )

    def actualizar(self, user, payload: PerfilUpdate) -> PerfilOut:
        u = self.repo.update(user, **payload.model_dump(exclude_unset=True))
        self.audit.log(usuario_id=u.id, accion="ACTUALIZAR_PERFIL", modulo="profiles", descripcion="Perfil actualizado")
        return self.obtener(u)

    def cambiar_password(self, user, payload: CambioPasswordRequest) -> dict:
        if not verify_password(payload.password_actual, user.password_hash):
            raise BusinessRuleError("La contraseña actual es incorrecta")
        self.repo.update(user, password_hash=hash_password(payload.nueva_password))
        self.audit.log(usuario_id=user.id, accion="CAMBIAR_PASSWORD", modulo="profiles", descripcion="Contraseña cambiada")
        return {"detail": "Contraseña actualizada"}
