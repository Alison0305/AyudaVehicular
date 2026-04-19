"""Schemas para reportes y métricas generales."""
from pydantic import BaseModel


class ReporteIncidentes(BaseModel):
    total: int
    por_estado: dict[str, int]
    por_categoria: dict[str, int]
    por_prioridad: dict[str, int]
    requieren_revision: int


class ReporteTiemposRespuesta(BaseModel):
    total_asignaciones_completadas: int
    tiempo_promedio_min: float
    tiempo_minimo_min: float | None
    tiempo_maximo_min: float | None


class ReportePagos(BaseModel):
    total_pagado: float
    total_pendiente: float
    total_fallidos: int
    pagos_por_metodo: dict[str, int]


class ReporteTalleres(BaseModel):
    total_talleres: int
    activos: int
    suspendidos: int
    inactivos: int
    asignaciones_promedio: float


class ReporteGeneral(BaseModel):
    incidentes: ReporteIncidentes
    tiempos: ReporteTiemposRespuesta
    pagos: ReportePagos
    talleres: ReporteTalleres
