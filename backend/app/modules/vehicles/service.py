"""Reglas de negocio del módulo vehículos."""
from sqlalchemy.orm import Session

from app.core.exceptions import ConflictError, ForbiddenError, NotFoundError
from app.modules.audit.service import AuditService
from app.modules.vehicles.repository import VehicleRepository
from app.modules.vehicles.schemas import VehiculoCreate, VehiculoUpdate


class VehicleService:
    def __init__(self, db: Session):
        self.db = db
        self.repo = VehicleRepository(db)
        self.audit = AuditService(db)

    def listar_propios(self, user_id: int):
        return self.repo.list_by_user(user_id)

    def listar_todos(self, skip: int = 0, limit: int = 100):
        return self.repo.list_all(skip=skip, limit=limit)

    def obtener_propio(self, vehiculo_id: int, user):
        v = self.repo.get(vehiculo_id)
        if not v:
            raise NotFoundError("Vehículo no encontrado")
        if v.propietario_id != user.id and (not user.rol or user.rol.nombre != "Administrador"):
            raise ForbiddenError("No es propietario del vehículo")
        return v

    def crear(self, payload: VehiculoCreate, propietario_id: int):
        if self.repo.get_by_placa(payload.placa):
            raise ConflictError("La placa ya está registrada")
        v = self.repo.create(propietario_id=propietario_id, **payload.model_dump())
        self.audit.log(
            usuario_id=propietario_id,
            accion="REGISTRAR_VEHICULO",
            modulo="vehicles",
            descripcion=f"Vehículo {v.placa} registrado",
        )
        return v

    def actualizar(self, vehiculo_id: int, payload: VehiculoUpdate, user):
        v = self.obtener_propio(vehiculo_id, user)
        v = self.repo.update(v, **payload.model_dump(exclude_unset=True))
        self.audit.log(
            usuario_id=user.id,
            accion="ACTUALIZAR_VEHICULO",
            modulo="vehicles",
            descripcion=f"Vehículo {v.placa} actualizado",
        )
        return v

    def desactivar(self, vehiculo_id: int, user):
        v = self.obtener_propio(vehiculo_id, user)
        v = self.repo.update(v, activo=False)
        self.audit.log(
            usuario_id=user.id,
            accion="DESACTIVAR_VEHICULO",
            modulo="vehicles",
            descripcion=f"Vehículo {v.placa} desactivado",
        )
        return v
