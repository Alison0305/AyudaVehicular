"""Servicio de reportes y métricas."""
from sqlalchemy.orm import Session

from app.modules.incidents.model import Incidente
from app.modules.reports.repository import ReportRepository
from app.modules.reports.schemas import (
    ReporteGeneral,
    ReporteIncidentes,
    ReportePagos,
    ReporteTalleres,
    ReporteTiemposRespuesta,
)


class ReportService:
    def __init__(self, db: Session):
        self.db = db
        self.repo = ReportRepository(db)

    def reporte_incidentes(self) -> ReporteIncidentes:
        return ReporteIncidentes(
            total=self.repo.total_incidentes(),
            por_estado=self.repo.incidentes_por(Incidente.estado),
            por_categoria=self.repo.incidentes_por(Incidente.categoria),
            por_prioridad=self.repo.incidentes_por(Incidente.prioridad),
            requieren_revision=self.repo.incidentes_revision(),
        )

    def reporte_tiempos(self) -> ReporteTiemposRespuesta:
        asignaciones = self.repo.asignaciones_completadas()
        if not asignaciones:
            return ReporteTiemposRespuesta(
                total_asignaciones_completadas=0,
                tiempo_promedio_min=0,
                tiempo_minimo_min=None,
                tiempo_maximo_min=None,
            )
        duraciones = [
            (a.completada_en - a.aceptada_en).total_seconds() / 60
            for a in asignaciones
            if a.completada_en and a.aceptada_en
        ]
        if not duraciones:
            return ReporteTiemposRespuesta(
                total_asignaciones_completadas=len(asignaciones),
                tiempo_promedio_min=0,
                tiempo_minimo_min=None,
                tiempo_maximo_min=None,
            )
        return ReporteTiemposRespuesta(
            total_asignaciones_completadas=len(asignaciones),
            tiempo_promedio_min=round(sum(duraciones) / len(duraciones), 2),
            tiempo_minimo_min=round(min(duraciones), 2),
            tiempo_maximo_min=round(max(duraciones), 2),
        )

    def reporte_pagos(self) -> ReportePagos:
        total_pagado, total_pendiente, fallidos, por_metodo = self.repo.pagos_totales()
        return ReportePagos(
            total_pagado=total_pagado,
            total_pendiente=total_pendiente,
            total_fallidos=fallidos,
            pagos_por_metodo=por_metodo,
        )

    def reporte_talleres(self) -> ReporteTalleres:
        total, activos, suspendidos, inactivos, promedio = self.repo.talleres_resumen()
        return ReporteTalleres(
            total_talleres=total,
            activos=activos,
            suspendidos=suspendidos,
            inactivos=inactivos,
            asignaciones_promedio=promedio,
        )

    def reporte_general(self) -> ReporteGeneral:
        return ReporteGeneral(
            incidentes=self.reporte_incidentes(),
            tiempos=self.reporte_tiempos(),
            pagos=self.reporte_pagos(),
            talleres=self.reporte_talleres(),
        )
