"""Acceso a datos de talleres y técnicos."""
from sqlalchemy.orm import Session

from app.modules.workshops.model import MetricasTaller, Taller, TallerServicio, Tecnico


class WorkshopRepository:
    def __init__(self, db: Session):
        self.db = db

    def get(self, taller_id: int) -> Taller | None:
        return self.db.get(Taller, taller_id)

    def get_by_email(self, email: str) -> Taller | None:
        return self.db.query(Taller).filter(Taller.email == email).first()

    def list(self, skip=0, limit=100, estado: str | None = None) -> list[Taller]:
        q = self.db.query(Taller)
        if estado:
            q = q.filter(Taller.estado_operativo == estado)
        return q.order_by(Taller.id).offset(skip).limit(limit).all()

    def create(self, **fields) -> Taller:
        t = Taller(**fields)
        self.db.add(t)
        self.db.commit()
        self.db.refresh(t)
        m = MetricasTaller(taller_id=t.id)
        self.db.add(m)
        self.db.commit()
        return t

    def update(self, t: Taller, **fields) -> Taller:
        for k, v in fields.items():
            if v is not None:
                setattr(t, k, v)
        self.db.add(t)
        self.db.commit()
        self.db.refresh(t)
        return t


class TechnicianRepository:
    def __init__(self, db: Session):
        self.db = db

    def get(self, tecnico_id: int) -> Tecnico | None:
        return self.db.get(Tecnico, tecnico_id)

    def get_by_user(self, usuario_id: int) -> Tecnico | None:
        return self.db.query(Tecnico).filter(Tecnico.usuario_id == usuario_id).first()

    def list_by_workshop(self, taller_id: int) -> list[Tecnico]:
        return self.db.query(Tecnico).filter(Tecnico.taller_id == taller_id).all()

    def list_disponibles(self, taller_id: int) -> list[Tecnico]:
        return (
            self.db.query(Tecnico)
            .filter(Tecnico.taller_id == taller_id, Tecnico.disponibilidad == "disponible")
            .all()
        )

    def create(self, **fields) -> Tecnico:
        t = Tecnico(**fields)
        self.db.add(t)
        self.db.commit()
        self.db.refresh(t)
        return t

    def update(self, t: Tecnico, **fields) -> Tecnico:
        for k, v in fields.items():
            if v is not None:
                setattr(t, k, v)
        self.db.add(t)
        self.db.commit()
        self.db.refresh(t)
        return t


class WorkshopServiceRepository:
    def __init__(self, db: Session):
        self.db = db

    def list(self, taller_id: int) -> list[TallerServicio]:
        return self.db.query(TallerServicio).filter(TallerServicio.taller_id == taller_id).all()

    def create(self, taller_id: int, **fields) -> TallerServicio:
        s = TallerServicio(taller_id=taller_id, **fields)
        self.db.add(s)
        self.db.commit()
        self.db.refresh(s)
        return s

    def delete(self, servicio_id: int) -> None:
        s = self.db.get(TallerServicio, servicio_id)
        if s:
            self.db.delete(s)
            self.db.commit()
