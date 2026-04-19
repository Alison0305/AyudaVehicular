"""Reglas de negocio del módulo de incidentes."""
from sqlalchemy.orm import Session

from app.core.exceptions import BusinessRuleError, ForbiddenError, NotFoundError
from app.modules.audit.service import AuditService
from app.modules.incidents.repository import IncidentRepository
from app.modules.incidents.schemas import (
    CambioEstadoIncidente,
    IncidenteCreate,
    RevisionCreate,
)
from app.modules.vehicles.repository import VehicleRepository

UMBRAL_CONFIANZA_IA = 0.6


class IncidentService:
    def __init__(self, db: Session):
        self.db = db
        self.repo = IncidentRepository(db)
        self.veh = VehicleRepository(db)
        self.audit = AuditService(db)

    def listar(self, user, skip=0, limit=100, estado=None, categoria=None, prioridad=None):
        rol = user.rol.nombre if user.rol else None
        usuario_id = None if rol == "Administrador" else user.id
        return self.repo.list(
            skip=skip,
            limit=limit,
            estado=estado,
            categoria=categoria,
            prioridad=prioridad,
            usuario_id=usuario_id,
        )

    def obtener(self, incidente_id: int, user):
        inc = self.repo.get(incidente_id)
        if not inc:
            raise NotFoundError("Incidente no encontrado")
        rol = user.rol.nombre if user.rol else None
        if rol not in ("Administrador", "Taller", "Tecnico") and inc.reportado_por_id != user.id:
            raise ForbiddenError("No autorizado")
        return inc

    def crear(self, payload: IncidenteCreate, user):
        vehiculo = self.veh.get(payload.vehiculo_id)
        if not vehiculo:
            raise NotFoundError("Vehículo no encontrado")
        if vehiculo.propietario_id != user.id and (not user.rol or user.rol.nombre != "Administrador"):
            raise ForbiddenError("No es propietario del vehículo")
        if not vehiculo.activo:
            raise BusinessRuleError("El vehículo no está activo")

        requiere_revision = bool(
            payload.confianza_ia is not None and payload.confianza_ia < UMBRAL_CONFIANZA_IA
        )

        data = payload.model_dump(exclude={"evidencias"})
        data["reportado_por_id"] = user.id
        data["requiere_revision_manual"] = requiere_revision

        inc = self.repo.create(**data)

        for ev in payload.evidencias:
            self.repo.add_evidencia(inc.id, **ev.model_dump())

        self.repo.add_historial(
            inc.id,
            estado_anterior=None,
            estado_nuevo=inc.estado,
            usuario_id=user.id,
            comentario="Creación de incidente",
        )

        if requiere_revision:
            self.repo.crear_revision(inc.id, motivo=f"Confianza IA baja ({payload.confianza_ia})")
            self.audit.log(
                usuario_id=user.id,
                accion="MARCAR_REVISION_IA",
                modulo="incidents",
                descripcion=f"Incidente {inc.id} marcado para revisión manual",
            )

        self.audit.log(
            usuario_id=user.id,
            accion="CREAR_INCIDENTE",
            modulo="incidents",
            descripcion=f"Incidente {inc.id} reportado para vehículo {vehiculo.placa}",
        )
        return self.repo.get(inc.id)

    def cambiar_estado(self, incidente_id: int, payload: CambioEstadoIncidente, user):
        inc = self.obtener(incidente_id, user)
        if inc.estado == payload.nuevo_estado:
            raise BusinessRuleError("El incidente ya está en ese estado")
        anterior = inc.estado
        inc = self.repo.update_estado(inc, payload.nuevo_estado)
        self.repo.add_historial(inc.id, anterior, payload.nuevo_estado, user.id, payload.comentario)
        self.audit.log(
            usuario_id=user.id,
            accion="CAMBIAR_ESTADO_INCIDENTE",
            modulo="incidents",
            descripcion=f"{anterior} -> {payload.nuevo_estado}",
        )
        return self.repo.get(inc.id)

    def crear_revision_manual(self, incidente_id: int, payload: RevisionCreate, user):
        inc = self.obtener(incidente_id, user)
        rev = self.repo.crear_revision(inc.id, payload.motivo, revisor_id=user.id)
        return rev
