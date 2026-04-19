"""Acceso a datos de bitácora."""
from sqlalchemy.orm import Session

from app.modules.audit.model import Bitacora
from app.modules.audit.schemas import BitacoraFilter


class AuditRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, **fields) -> Bitacora:
        b = Bitacora(**fields)
        self.db.add(b)
        self.db.commit()
        self.db.refresh(b)
        return b

    def search(self, f: BitacoraFilter, skip: int = 0, limit: int = 100) -> list[Bitacora]:
        q = self.db.query(Bitacora)
        if f.usuario_id is not None:
            q = q.filter(Bitacora.usuario_id == f.usuario_id)
        if f.modulo:
            q = q.filter(Bitacora.modulo == f.modulo)
        if f.accion:
            q = q.filter(Bitacora.accion == f.accion)
        if f.desde:
            q = q.filter(Bitacora.creado_en >= f.desde)
        if f.hasta:
            q = q.filter(Bitacora.creado_en <= f.hasta)
        return q.order_by(Bitacora.id.desc()).offset(skip).limit(limit).all()
