"""Reglas de negocio del módulo talleres."""
from sqlalchemy.orm import Session

from app.core.exceptions import ConflictError, NotFoundError
from app.core.security import hash_password
from app.modules.audit.service import AuditService
from app.modules.users.repository import UserRepository
from app.modules.workshops.repository import (
    TechnicianRepository,
    WorkshopRepository,
    WorkshopServiceRepository,
)
from app.modules.workshops.schemas import (
    TallerCreate,
    TallerServicioCreate,
    TallerUpdate,
    TecnicoCreate,
    TecnicoUpdate,
)


class WorkshopService:
    def __init__(self, db: Session):
        self.db = db
        self.repo = WorkshopRepository(db)
        self.tec_repo = TechnicianRepository(db)
        self.svc_repo = WorkshopServiceRepository(db)
        self.users = UserRepository(db)
        self.audit = AuditService(db)

    def listar(self, skip=0, limit=100, estado: str | None = None):
        return self.repo.list(skip=skip, limit=limit, estado=estado)

    def obtener(self, taller_id: int):
        t = self.repo.get(taller_id)
        if not t:
            raise NotFoundError("Taller no encontrado")
        return t

    def crear(self, payload: TallerCreate, actor_id: int | None = None):
        if self.repo.get_by_email(payload.email):
            raise ConflictError("Email de taller ya registrado")
        data = payload.model_dump(exclude={"password"})
        data["password_hash"] = hash_password(payload.password)
        t = self.repo.create(**data)
        self.audit.log(usuario_id=actor_id, accion="CREAR_TALLER", modulo="workshops", descripcion=f"Taller {t.nombre} creado")
        return t

    def actualizar(self, taller_id: int, payload: TallerUpdate, actor_id: int | None = None):
        t = self.obtener(taller_id)
        t = self.repo.update(t, **payload.model_dump(exclude_unset=True))
        self.audit.log(usuario_id=actor_id, accion="ACTUALIZAR_TALLER", modulo="workshops", descripcion=f"Taller {t.nombre} actualizado")
        return t

    def crear_tecnico(self, payload: TecnicoCreate, actor_id: int | None = None):
        usuario = self.users.get(payload.usuario_id)
        if not usuario:
            raise NotFoundError("Usuario no encontrado")
        taller = self.obtener(payload.taller_id)
        if self.tec_repo.get_by_user(payload.usuario_id):
            raise ConflictError("El usuario ya está asociado como técnico")
        t = self.tec_repo.create(**payload.model_dump())
        self.audit.log(
            usuario_id=actor_id,
            accion="CREAR_TECNICO",
            modulo="workshops",
            descripcion=f"Técnico {usuario.username} en taller {taller.nombre}",
        )
        return t

    def actualizar_tecnico(self, tecnico_id: int, payload: TecnicoUpdate, actor_id: int | None = None):
        t = self.tec_repo.get(tecnico_id)
        if not t:
            raise NotFoundError("Técnico no encontrado")
        t = self.tec_repo.update(t, **payload.model_dump(exclude_unset=True))
        self.audit.log(usuario_id=actor_id, accion="ACTUALIZAR_TECNICO", modulo="workshops")
        return t

    def listar_tecnicos(self, taller_id: int):
        self.obtener(taller_id)
        return self.tec_repo.list_by_workshop(taller_id)

    def listar_servicios(self, taller_id: int):
        self.obtener(taller_id)
        return self.svc_repo.list(taller_id)

    def crear_servicio(self, taller_id: int, payload: TallerServicioCreate):
        self.obtener(taller_id)
        return self.svc_repo.create(taller_id, **payload.model_dump())

    def eliminar_servicio(self, servicio_id: int):
        self.svc_repo.delete(servicio_id)
