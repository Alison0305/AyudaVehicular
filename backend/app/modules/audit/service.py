"""Servicio de bitácora general (acciones sensibles)."""
from sqlalchemy.orm import Session

from app.modules.audit.repository import AuditRepository
from app.modules.audit.schemas import BitacoraFilter


class AuditService:
    def __init__(self, db: Session):
        self.repo = AuditRepository(db)

    def log(
        self,
        accion: str,
        modulo: str,
        usuario_id: int | None = None,
        descripcion: str | None = None,
        ip: str | None = None,
        ua: str | None = None,
    ):
        return self.repo.create(
            usuario_id=usuario_id,
            accion=accion,
            modulo=modulo,
            descripcion=descripcion,
            ip_origen=ip,
            user_agent=ua,
        )

    def listar(self, f: BitacoraFilter, skip: int = 0, limit: int = 100):
        return self.repo.search(f, skip=skip, limit=limit)
