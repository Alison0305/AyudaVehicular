"""Reglas de negocio de pagos, comisiones y calificaciones."""
from sqlalchemy.orm import Session

from app.core.exceptions import BusinessRuleError, NotFoundError
from app.modules.audit.service import AuditService
from app.modules.payments.repository import PaymentRepository
from app.modules.payments.schemas import (
    CalificacionCreate,
    PagoCreate,
    PagoEstado,
)
from app.modules.requests.repository import AssignmentRequestRepository

PORCENTAJE_PLATAFORMA = 10.0


class PaymentService:
    def __init__(self, db: Session):
        self.db = db
        self.repo = PaymentRepository(db)
        self.requests = AssignmentRequestRepository(db)
        self.audit = AuditService(db)

    def listar(self, estado: str | None = None):
        return self.repo.list(estado=estado)

    def registrar_pago(self, payload: PagoCreate, actor_id: int | None = None):
        asignacion = self.requests.get(payload.asignacion_id)
        if not asignacion:
            raise NotFoundError("Asignación no encontrada")
        if asignacion.pago is not None:
            raise BusinessRuleError("La asignación ya tiene un pago registrado")

        pago = self.repo.create(**payload.model_dump())
        monto_plataforma = round(float(pago.monto) * PORCENTAJE_PLATAFORMA / 100, 2)
        monto_taller = round(float(pago.monto) - monto_plataforma, 2)
        self.repo.create_comision(
            asignacion_id=pago.asignacion_id,
            porcentaje=PORCENTAJE_PLATAFORMA,
            monto_plataforma=monto_plataforma,
            monto_taller=monto_taller,
            estado="pendiente",
        )
        self.audit.log(usuario_id=actor_id, accion="REGISTRAR_PAGO", modulo="payments", descripcion=f"Pago {pago.id} por {pago.monto}")
        return pago

    def cambiar_estado(self, pago_id: int, payload: PagoEstado, actor_id: int | None = None):
        p = self.repo.get(pago_id)
        if not p:
            raise NotFoundError("Pago no encontrado")
        p = self.repo.update_estado(p, payload.nuevo_estado)
        self.audit.log(usuario_id=actor_id, accion="CAMBIAR_ESTADO_PAGO", modulo="payments", descripcion=f"Pago {p.id} -> {p.estado}")
        return p

    def registrar_calificacion(self, payload: CalificacionCreate, cliente_id: int):
        asignacion = self.requests.get(payload.asignacion_id)
        if not asignacion:
            raise NotFoundError("Asignación no encontrada")
        if asignacion.calificacion is not None:
            raise BusinessRuleError("Ya existe calificación para esta asignación")
        if asignacion.estado != "completada":
            raise BusinessRuleError("Sólo se puede calificar asignaciones completadas")
        c = self.repo.create_calificacion(cliente_id=cliente_id, **payload.model_dump())
        self.audit.log(usuario_id=cliente_id, accion="CALIFICAR_ASIGNACION", modulo="payments", descripcion=f"Puntaje {c.puntaje}")
        return c
