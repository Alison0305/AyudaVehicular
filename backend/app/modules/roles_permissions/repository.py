"""Acceso a datos de roles y permisos."""
from sqlalchemy.orm import Session

from app.modules.roles_permissions.model import Permiso, Rol


class RoleRepository:
    def __init__(self, db: Session):
        self.db = db

    def get(self, rol_id: int) -> Rol | None:
        return self.db.get(Rol, rol_id)

    def get_by_name(self, nombre: str) -> Rol | None:
        return self.db.query(Rol).filter(Rol.nombre == nombre).first()

    def list(self) -> list[Rol]:
        return self.db.query(Rol).order_by(Rol.id).all()

    def create(self, nombre: str, descripcion: str | None, permisos: list[Permiso]) -> Rol:
        rol = Rol(nombre=nombre, descripcion=descripcion, permisos=permisos)
        self.db.add(rol)
        self.db.commit()
        self.db.refresh(rol)
        return rol

    def update(self, rol: Rol, **fields) -> Rol:
        permisos = fields.pop("permisos", None)
        for k, v in fields.items():
            if v is not None:
                setattr(rol, k, v)
        if permisos is not None:
            rol.permisos = permisos
        self.db.add(rol)
        self.db.commit()
        self.db.refresh(rol)
        return rol


class PermissionRepository:
    def __init__(self, db: Session):
        self.db = db

    def get(self, permiso_id: int) -> Permiso | None:
        return self.db.get(Permiso, permiso_id)

    def list(self, modulo: str | None = None) -> list[Permiso]:
        q = self.db.query(Permiso)
        if modulo:
            q = q.filter(Permiso.modulo == modulo)
        return q.order_by(Permiso.modulo, Permiso.codigo).all()

    def get_by_ids(self, ids: list[int]) -> list[Permiso]:
        if not ids:
            return []
        return self.db.query(Permiso).filter(Permiso.id.in_(ids)).all()

    def get_or_create(self, codigo: str, descripcion: str | None = None, modulo: str | None = None) -> Permiso:
        p = self.db.query(Permiso).filter(Permiso.codigo == codigo).first()
        if p:
            return p
        p = Permiso(codigo=codigo, descripcion=descripcion, modulo=modulo)
        self.db.add(p)
        self.db.commit()
        self.db.refresh(p)
        return p
