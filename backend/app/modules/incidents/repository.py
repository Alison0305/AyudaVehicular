"""Repositorio de incidentes."""
from sqlalchemy.orm import Session, selectinload

from app.modules.incidents.model import (
    Evidencia,
    HistorialIncidente,
    Incidente,
    RevisionIncidente,
)


class IncidentRepository:
    def __init__(self, db: Session):
        self.db = db

    def get(self, incidente_id: int) -> Incidente | None:
        return (
            self.db.query(Incidente)
            .options(selectinload(Incidente.evidencias), selectinload(Incidente.historial))
            .filter(Incidente.id == incidente_id)
            .first()
        )

    def list(
        self,
        skip=0,
        limit=100,
        estado: str | None = None,
        categoria: str | None = None,
        prioridad: str | None = None,
        usuario_id: int | None = None,
    ) -> list[Incidente]:
        q = self.db.query(Incidente).options(
            selectinload(Incidente.evidencias), selectinload(Incidente.historial)
        )
        if estado:
            q = q.filter(Incidente.estado == estado)
        if categoria:
            q = q.filter(Incidente.categoria == categoria)
        if prioridad:
            q = q.filter(Incidente.prioridad == prioridad)
        if usuario_id is not None:
            q = q.filter(Incidente.reportado_por_id == usuario_id)
        return q.order_by(Incidente.id.desc()).offset(skip).limit(limit).all()

    def create(self, **fields) -> Incidente:
        inc = Incidente(**fields)
        self.db.add(inc)
        self.db.commit()
        self.db.refresh(inc)
        return inc

    def add_evidencia(self, incidente_id: int, **fields) -> Evidencia:
        e = Evidencia(incidente_id=incidente_id, **fields)
        self.db.add(e)
        self.db.commit()
        self.db.refresh(e)
        return e

    def add_historial(self, incidente_id: int, estado_anterior: str | None, estado_nuevo: str, usuario_id: int | None, comentario: str | None) -> HistorialIncidente:
        h = HistorialIncidente(
            incidente_id=incidente_id,
            estado_anterior=estado_anterior,
            estado_nuevo=estado_nuevo,
            usuario_id=usuario_id,
            comentario=comentario,
        )
        self.db.add(h)
        self.db.commit()
        self.db.refresh(h)
        return h

    def update_estado(self, inc: Incidente, nuevo: str) -> Incidente:
        inc.estado = nuevo
        self.db.add(inc)
        self.db.commit()
        self.db.refresh(inc)
        return inc

    def crear_revision(self, incidente_id: int, motivo: str, revisor_id: int | None = None) -> RevisionIncidente:
        r = RevisionIncidente(incidente_id=incidente_id, motivo=motivo, revisor_id=revisor_id)
        self.db.add(r)
        self.db.commit()
        self.db.refresh(r)
        return r
