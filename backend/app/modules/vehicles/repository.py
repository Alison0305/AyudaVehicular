"""Acceso a datos de vehículos."""
from sqlalchemy.orm import Session

from app.modules.vehicles.model import Vehiculo


class VehicleRepository:
    def __init__(self, db: Session):
        self.db = db

    def get(self, vehiculo_id: int) -> Vehiculo | None:
        return self.db.get(Vehiculo, vehiculo_id)

    def get_by_placa(self, placa: str) -> Vehiculo | None:
        return self.db.query(Vehiculo).filter(Vehiculo.placa == placa.upper()).first()

    def list_by_user(self, user_id: int) -> list[Vehiculo]:
        return (
            self.db.query(Vehiculo)
            .filter(Vehiculo.propietario_id == user_id)
            .order_by(Vehiculo.id.desc())
            .all()
        )

    def list_all(self, skip=0, limit=100) -> list[Vehiculo]:
        return self.db.query(Vehiculo).order_by(Vehiculo.id.desc()).offset(skip).limit(limit).all()

    def create(self, **fields) -> Vehiculo:
        v = Vehiculo(**fields)
        self.db.add(v)
        self.db.commit()
        self.db.refresh(v)
        return v

    def update(self, v: Vehiculo, **fields) -> Vehiculo:
        for k, val in fields.items():
            if val is not None:
                setattr(v, k, val)
        self.db.add(v)
        self.db.commit()
        self.db.refresh(v)
        return v
