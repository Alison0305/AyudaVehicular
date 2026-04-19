"""Endpoints de reportes."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.dependencies import get_db
from app.core.permissions import require_roles
from app.modules.reports.schemas import (
    ReporteGeneral,
    ReporteIncidentes,
    ReportePagos,
    ReporteTalleres,
    ReporteTiemposRespuesta,
)
from app.modules.reports.service import ReportService

router = APIRouter(prefix="/reportes", tags=["Reportes"])


@router.get("/incidentes", response_model=ReporteIncidentes, summary="Reporte de incidentes")
def incidentes(db: Session = Depends(get_db), _=Depends(require_roles("Administrador"))):
    return ReportService(db).reporte_incidentes()


@router.get("/tiempos-respuesta", response_model=ReporteTiemposRespuesta, summary="Reporte de tiempos de respuesta")
def tiempos(db: Session = Depends(get_db), _=Depends(require_roles("Administrador"))):
    return ReportService(db).reporte_tiempos()


@router.get("/pagos", response_model=ReportePagos, summary="Reporte de pagos")
def pagos(db: Session = Depends(get_db), _=Depends(require_roles("Administrador"))):
    return ReportService(db).reporte_pagos()


@router.get("/talleres", response_model=ReporteTalleres, summary="Reporte de talleres")
def talleres(db: Session = Depends(get_db), _=Depends(require_roles("Administrador"))):
    return ReportService(db).reporte_talleres()


@router.get("/general", response_model=ReporteGeneral, summary="Métricas generales del sistema")
def general(db: Session = Depends(get_db), _=Depends(require_roles("Administrador"))):
    return ReportService(db).reporte_general()
