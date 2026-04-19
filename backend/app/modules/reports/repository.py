"""Consultas agregadas para reportes."""
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.modules.incidents.model import Incidente
from app.modules.payments.model import Pago
from app.modules.requests.model import Asignacion
from app.modules.workshops.model import Taller


class ReportRepository:
    def __init__(self, db: Session):
        self.db = db

    def incidentes_por(self, columna):
        return dict(self.db.query(columna, func.count(Incidente.id)).group_by(columna).all())

    def total_incidentes(self) -> int:
        return self.db.query(func.count(Incidente.id)).scalar() or 0

    def incidentes_revision(self) -> int:
        return self.db.query(func.count(Incidente.id)).filter(Incidente.requiere_revision_manual.is_(True)).scalar() or 0

    def asignaciones_completadas(self) -> list[Asignacion]:
        return (
            self.db.query(Asignacion)
            .filter(Asignacion.estado == "completada", Asignacion.aceptada_en.isnot(None), Asignacion.completada_en.isnot(None))
            .all()
        )

    def pagos_totales(self) -> tuple[float, float, int, dict[str, int]]:
        total_pagado = self.db.query(func.coalesce(func.sum(Pago.monto), 0)).filter(Pago.estado == "pagado").scalar() or 0
        total_pendiente = self.db.query(func.coalesce(func.sum(Pago.monto), 0)).filter(Pago.estado == "pendiente").scalar() or 0
        total_fallidos = self.db.query(func.count(Pago.id)).filter(Pago.estado == "fallido").scalar() or 0
        por_metodo = dict(self.db.query(Pago.metodo, func.count(Pago.id)).group_by(Pago.metodo).all())
        return float(total_pagado), float(total_pendiente), int(total_fallidos), por_metodo

    def talleres_resumen(self) -> tuple[int, int, int, int, float]:
        total = self.db.query(func.count(Taller.id)).scalar() or 0
        activos = self.db.query(func.count(Taller.id)).filter(Taller.estado_operativo == "activo").scalar() or 0
        suspendidos = self.db.query(func.count(Taller.id)).filter(Taller.estado_operativo == "suspendido").scalar() or 0
        inactivos = self.db.query(func.count(Taller.id)).filter(Taller.estado_operativo == "inactivo").scalar() or 0
        if total > 0:
            promedio = (self.db.query(func.count(Asignacion.id)).scalar() or 0) / total
        else:
            promedio = 0
        return total, activos, suspendidos, inactivos, round(promedio, 2)
