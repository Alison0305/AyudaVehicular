"""Endpoints de talleres y técnicos."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.dependencies import get_db
from app.core.permissions import require_roles
from app.modules.workshops.schemas import (
    TallerCreate,
    TallerOut,
    TallerServicioCreate,
    TallerServicioOut,
    TallerUpdate,
    TecnicoCreate,
    TecnicoOut,
    TecnicoUpdate,
)
from app.modules.workshops.service import WorkshopService

router = APIRouter(prefix="/talleres", tags=["Talleres y Técnicos"])


@router.get("", response_model=list[TallerOut], summary="Listar talleres")
def listar(estado: str | None = None, db: Session = Depends(get_db), _=Depends(require_roles("Administrador", "Cliente"))):
    return WorkshopService(db).listar(estado=estado)


@router.post("", response_model=TallerOut, status_code=201, summary="Crear taller")
def crear(payload: TallerCreate, db: Session = Depends(get_db), actor=Depends(require_roles("Administrador"))):
    return WorkshopService(db).crear(payload, actor_id=actor.id)


@router.get("/{taller_id}", response_model=TallerOut, summary="Obtener taller")
def obtener(taller_id: int, db: Session = Depends(get_db), _=Depends(require_roles("Administrador", "Taller"))):
    return WorkshopService(db).obtener(taller_id)


@router.put("/{taller_id}", response_model=TallerOut, summary="Actualizar taller")
def actualizar(taller_id: int, payload: TallerUpdate, db: Session = Depends(get_db), actor=Depends(require_roles("Administrador", "Taller"))):
    return WorkshopService(db).actualizar(taller_id, payload, actor_id=actor.id)


@router.get("/{taller_id}/tecnicos", response_model=list[TecnicoOut], summary="Listar técnicos de un taller")
def listar_tecnicos(taller_id: int, db: Session = Depends(get_db), _=Depends(require_roles("Administrador", "Taller"))):
    return WorkshopService(db).listar_tecnicos(taller_id)


@router.post("/tecnicos", response_model=TecnicoOut, status_code=201, summary="Registrar técnico")
def crear_tecnico(payload: TecnicoCreate, db: Session = Depends(get_db), actor=Depends(require_roles("Administrador", "Taller"))):
    return WorkshopService(db).crear_tecnico(payload, actor_id=actor.id)


@router.put("/tecnicos/{tecnico_id}", response_model=TecnicoOut, summary="Actualizar técnico")
def actualizar_tecnico(tecnico_id: int, payload: TecnicoUpdate, db: Session = Depends(get_db), actor=Depends(require_roles("Administrador", "Taller", "Tecnico"))):
    return WorkshopService(db).actualizar_tecnico(tecnico_id, payload, actor_id=actor.id)


@router.get("/{taller_id}/servicios", response_model=list[TallerServicioOut], summary="Listar servicios del taller")
def listar_servicios(taller_id: int, db: Session = Depends(get_db), _=Depends(require_roles("Administrador", "Taller", "Cliente"))):
    return WorkshopService(db).listar_servicios(taller_id)


@router.post("/{taller_id}/servicios", response_model=TallerServicioOut, status_code=201, summary="Crear servicio")
def crear_servicio(taller_id: int, payload: TallerServicioCreate, db: Session = Depends(get_db), _=Depends(require_roles("Administrador", "Taller"))):
    return WorkshopService(db).crear_servicio(taller_id, payload)


@router.delete("/servicios/{servicio_id}", status_code=204, summary="Eliminar servicio del taller")
def eliminar_servicio(servicio_id: int, db: Session = Depends(get_db), _=Depends(require_roles("Administrador", "Taller"))):
    WorkshopService(db).eliminar_servicio(servicio_id)
    return None
