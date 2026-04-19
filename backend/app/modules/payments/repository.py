"""Repositorio de pagos, comisiones y calificaciones."""
from sqlalchemy.orm import Session

from app.modules.payments.model import Calificacion, ComisionTaller, Pago


class PaymentRepository:
    def __init__(self, db: Session):
        self.db = db

    def get(self, pago_id: int) -> Pago | None:
        return self.db.get(Pago, pago_id)

    def list(self, estado: str | None = None) -> list[Pago]:
        q = self.db.query(Pago)
        if estado:
            q = q.filter(Pago.estado == estado)
        return q.order_by(Pago.id.desc()).all()

    def create(self, **fields) -> Pago:
        p = Pago(**fields)
        self.db.add(p)
        self.db.commit()
        self.db.refresh(p)
        return p

    def update_estado(self, p: Pago, nuevo: str) -> Pago:
        p.estado = nuevo
        self.db.add(p)
        self.db.commit()
        self.db.refresh(p)
        return p

    def create_comision(self, **fields) -> ComisionTaller:
        c = ComisionTaller(**fields)
        self.db.add(c)
        self.db.commit()
        self.db.refresh(c)
        return c

    def create_calificacion(self, **fields) -> Calificacion:
        c = Calificacion(**fields)
        self.db.add(c)
        self.db.commit()
        self.db.refresh(c)
        return c
