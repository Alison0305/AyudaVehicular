"""Servicio de comunicaciones (mensajes y notificaciones)."""
from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundError
from app.modules.communications.repository import CommunicationRepository
from app.modules.communications.schemas import ComunicacionCreate
from app.modules.incidents.model import Incidente
from app.modules.workshops.model import Tecnico


class CommunicationService:
    def __init__(self, db: Session):
        self.db = db
        self.repo = CommunicationRepository(db)

    def listar(self, user_id: int, solo_no_leidos: bool = False):
        return self.repo.list_for_user(user_id, solo_no_leidos=solo_no_leidos)

    def crear(self, payload: ComunicacionCreate, remitente_id: int):
        return self.repo.create(remitente_id=remitente_id, **payload.model_dump())

    def marcar_leido(self, comm_id: int, user_id: int):
        c = self.repo.get(comm_id)
        if not c or c.destinatario_id != user_id:
            raise NotFoundError("Mensaje no encontrado")
        return self.repo.mark_leido(c)

    def notificar_taller(self, taller_id: int, asunto: str, mensaje: str):
        tecnicos = self.db.query(Tecnico).filter(Tecnico.taller_id == taller_id).all()
        for t in tecnicos:
            self.repo.create(
                destinatario_id=t.usuario_id,
                tipo="notificacion",
                asunto=asunto,
                mensaje=mensaje,
            )

    def notificar_cliente_incidente(self, incidente_id: int, asunto: str, mensaje: str):
        inc = self.db.get(Incidente, incidente_id)
        if not inc:
            return
        self.repo.create(
            destinatario_id=inc.reportado_por_id,
            incidente_id=incidente_id,
            tipo="cambio_estado",
            asunto=asunto,
            mensaje=mensaje,
        )
