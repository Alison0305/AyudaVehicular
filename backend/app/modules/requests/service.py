"""Reglas de negocio de las solicitudes (asignaciones)."""
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.core.exceptions import BusinessRuleError, ConflictError, NotFoundError
from app.modules.audit.service import AuditService
from app.modules.communications.service import CommunicationService
from app.modules.incidents.repository import IncidentRepository
from app.modules.requests.repository import AssignmentRequestRepository
from app.modules.requests.schemas import AsignacionCreate, CambioEstadoAsignacion
from app.modules.workshops.repository import TechnicianRepository, WorkshopRepository

ESTADO_TRANSICIONES = {
    "propuesta": {"pendiente", "rechazada", "cancelada"},
    "pendiente": {"aceptada", "rechazada", "cancelada"},
    "aceptada": {"en_camino", "cancelada"},
    "en_camino": {"en_sitio", "cancelada"},
    "en_sitio": {"completada", "cancelada"},
    "completada": set(),
    "rechazada": set(),
    "cancelada": set(),
}


class RequestService:
    def __init__(self, db: Session):
        self.db = db
        self.repo = AssignmentRequestRepository(db)
        self.workshops = WorkshopRepository(db)
        self.technicians = TechnicianRepository(db)
        self.incidents = IncidentRepository(db)
        self.audit = AuditService(db)
        self.comms = CommunicationService(db)

    def listar(self, estado=None, taller_id=None, tecnico_id=None, skip=0, limit=100):
        return self.repo.list(estado=estado, taller_id=taller_id, tecnico_id=tecnico_id, skip=skip, limit=limit)

    def obtener(self, asignacion_id: int):
        a = self.repo.get(asignacion_id)
        if not a:
            raise NotFoundError("Asignación no encontrada")
        return a

    def crear(self, payload: AsignacionCreate, actor_id: int | None = None):
        if self.repo.get_by_incidente(payload.incidente_id):
            raise ConflictError("El incidente ya tiene una asignación")
        if not self.incidents.get(payload.incidente_id):
            raise NotFoundError("Incidente no encontrado")
        if not self.workshops.get(payload.taller_id):
            raise NotFoundError("Taller no encontrado")
        if payload.tecnico_id and not self.technicians.get(payload.tecnico_id):
            raise NotFoundError("Técnico no encontrado")

        a = self.repo.create(**payload.model_dump(), estado="pendiente")
        self.repo.add_historial(a.id, None, "pendiente", actor_id, "Asignación creada")
        self.comms.notificar_taller(a.taller_id, "Nueva solicitud asignada", f"Incidente {a.incidente_id} pendiente de aceptación")
        self.audit.log(usuario_id=actor_id, accion="CREAR_ASIGNACION", modulo="requests", descripcion=f"Asignación {a.id} para incidente {a.incidente_id}")
        return self.repo.get(a.id)

    def cambiar_estado(self, asignacion_id: int, payload: CambioEstadoAsignacion, actor_id: int | None = None):
        a = self.obtener(asignacion_id)
        permitidos = ESTADO_TRANSICIONES.get(a.estado, set())
        if payload.nuevo_estado not in permitidos:
            raise BusinessRuleError(f"Transición inválida {a.estado} -> {payload.nuevo_estado}")

        anterior = a.estado
        timestamps: dict = {}
        if payload.nuevo_estado == "aceptada":
            timestamps["aceptada_en"] = datetime.now(timezone.utc)
        if payload.nuevo_estado == "en_camino":
            timestamps["iniciada_en"] = datetime.now(timezone.utc)
        if payload.nuevo_estado == "completada":
            timestamps["completada_en"] = datetime.now(timezone.utc)
        if payload.nuevo_estado == "rechazada" and payload.motivo_rechazo:
            timestamps["motivo_rechazo"] = payload.motivo_rechazo

        a = self.repo.update(a, estado=payload.nuevo_estado, **timestamps)
        self.repo.add_historial(a.id, anterior, payload.nuevo_estado, actor_id, payload.comentario)

        self.comms.notificar_cliente_incidente(
            a.incidente_id,
            asunto=f"Solicitud {a.id} actualizada",
            mensaje=f"Estado: {anterior} -> {payload.nuevo_estado}",
        )

        self.audit.log(
            usuario_id=actor_id,
            accion="CAMBIAR_ESTADO_ASIGNACION",
            modulo="requests",
            descripcion=f"{anterior} -> {payload.nuevo_estado} en asignación {a.id}",
        )
        return self.repo.get(a.id)
