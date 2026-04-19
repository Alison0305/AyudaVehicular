"""Repositorio de asignaciones."""
from sqlalchemy.orm import Session, selectinload

from app.modules.requests.model import Asignacion, HistorialAsignacion


class AssignmentRequestRepository:
    def __init__(self, db: Session):
        self.db = db

    def get(self, asignacion_id: int) -> Asignacion | None:
        return (
            self.db.query(Asignacion)
            .options(selectinload(Asignacion.historial))
            .filter(Asignacion.id == asignacion_id)
            .first()
        )

    def get_by_incidente(self, incidente_id: int) -> Asignacion | None:
        return self.db.query(Asignacion).filter(Asignacion.incidente_id == incidente_id).first()

    def list(
        self,
        skip=0,
        limit=100,
        estado: str | None = None,
        taller_id: int | None = None,
        tecnico_id: int | None = None,
    ) -> list[Asignacion]:
        q = self.db.query(Asignacion).options(selectinload(Asignacion.historial))
        if estado:
            q = q.filter(Asignacion.estado == estado)
        if taller_id:
            q = q.filter(Asignacion.taller_id == taller_id)
        if tecnico_id:
            q = q.filter(Asignacion.tecnico_id == tecnico_id)
        return q.order_by(Asignacion.id.desc()).offset(skip).limit(limit).all()

    def create(self, **fields) -> Asignacion:
        a = Asignacion(**fields)
        self.db.add(a)
        self.db.commit()
        self.db.refresh(a)
        return a

    def update(self, a: Asignacion, **fields) -> Asignacion:
        for k, v in fields.items():
            if v is not None:
                setattr(a, k, v)
        self.db.add(a)
        self.db.commit()
        self.db.refresh(a)
        return a

    def add_historial(self, asignacion_id: int, estado_anterior: str | None, estado_nuevo: str, usuario_id: int | None, comentario: str | None) -> HistorialAsignacion:
        h = HistorialAsignacion(
            asignacion_id=asignacion_id,
            estado_anterior=estado_anterior,
            estado_nuevo=estado_nuevo,
            usuario_id=usuario_id,
            comentario=comentario,
        )
        self.db.add(h)
        self.db.commit()
        self.db.refresh(h)
        return h
