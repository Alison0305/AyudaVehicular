"""Endpoints de vehículos."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_active_user, get_db
from app.core.permissions import require_roles
from app.modules.vehicles.schemas import VehiculoCreate, VehiculoOut, VehiculoUpdate
from app.modules.vehicles.service import VehicleService

router = APIRouter(prefix="/vehiculos", tags=["Vehículos"])


@router.get("", response_model=list[VehiculoOut], summary="Listar mis vehículos")
def listar_propios(db: Session = Depends(get_db), user=Depends(get_current_active_user)):
    return VehicleService(db).listar_propios(user.id)


@router.get("/admin/todos", response_model=list[VehiculoOut], summary="Listar todos (admin)")
def listar_todos(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    _=Depends(require_roles("Administrador")),
):
    return VehicleService(db).listar_todos(skip=skip, limit=limit)


@router.post("", response_model=VehiculoOut, status_code=201, summary="Registrar vehículo")
def crear(payload: VehiculoCreate, db: Session = Depends(get_db), user=Depends(get_current_active_user)):
    return VehicleService(db).crear(payload, propietario_id=user.id)


@router.put("/{vehiculo_id}", response_model=VehiculoOut, summary="Actualizar vehículo")
def actualizar(
    vehiculo_id: int,
    payload: VehiculoUpdate,
    db: Session = Depends(get_db),
    user=Depends(get_current_active_user),
):
    return VehicleService(db).actualizar(vehiculo_id, payload, user)


@router.delete("/{vehiculo_id}", response_model=VehiculoOut, summary="Desactivar vehículo")
def desactivar(
    vehiculo_id: int,
    db: Session = Depends(get_db),
    user=Depends(get_current_active_user),
):
    return VehicleService(db).desactivar(vehiculo_id, user)
