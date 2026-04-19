"""Repositorio del motor de asignación (reutiliza talleres/técnicos)."""
from sqlalchemy.orm import Session

from app.modules.workshops.model import Taller, Tecnico


class AssignmentRepository:
    def __init__(self, db: Session):
        self.db = db

    def talleres_activos(self) -> list[Taller]:
        return self.db.query(Taller).filter(Taller.estado_operativo == "activo").all()

    def tecnicos_disponibles(self, taller_id: int) -> list[Tecnico]:
        return (
            self.db.query(Tecnico)
            .filter(Tecnico.taller_id == taller_id, Tecnico.disponibilidad == "disponible")
            .all()
        )
