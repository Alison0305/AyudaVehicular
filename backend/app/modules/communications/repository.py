"""Repositorio de comunicaciones."""
from sqlalchemy.orm import Session

from app.modules.communications.model import Comunicacion


class CommunicationRepository:
    def __init__(self, db: Session):
        self.db = db

    def get(self, comm_id: int) -> Comunicacion | None:
        return self.db.get(Comunicacion, comm_id)

    def list_for_user(self, user_id: int, solo_no_leidos: bool = False) -> list[Comunicacion]:
        q = self.db.query(Comunicacion).filter(Comunicacion.destinatario_id == user_id)
        if solo_no_leidos:
            q = q.filter(Comunicacion.leido.is_(False))
        return q.order_by(Comunicacion.id.desc()).all()

    def create(self, **fields) -> Comunicacion:
        c = Comunicacion(**fields)
        self.db.add(c)
        self.db.commit()
        self.db.refresh(c)
        return c

    def mark_leido(self, c: Comunicacion) -> Comunicacion:
        c.leido = True
        c.estado = "leido"
        self.db.add(c)
        self.db.commit()
        self.db.refresh(c)
        return c
