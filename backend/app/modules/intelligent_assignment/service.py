"""Motor heurístico de asignación inteligente.

Esta arquitectura está lista para evolucionar a un modelo más complejo
(machine learning, reglas dinámicas, etc.). Inicialmente se calcula un score
ponderado a partir de:
  - distancia geográfica al taller
  - disponibilidad de técnicos
  - calificación promedio del taller / técnico
  - prioridad del incidente
  - estado operativo del taller
"""
from math import asin, cos, radians, sin, sqrt

from sqlalchemy.orm import Session

from app.core.exceptions import BusinessRuleError
from app.modules.incidents.repository import IncidentRepository
from app.modules.intelligent_assignment.repository import AssignmentRepository
from app.modules.intelligent_assignment.schemas import PropuestaAsignacion

PESO_DISTANCIA = 0.45
PESO_DISPONIBILIDAD = 0.20
PESO_CALIFICACION = 0.20
PESO_PRIORIDAD = 0.15

PRIORIDAD_FACTOR = {"baja": 0.6, "media": 0.8, "alta": 0.95, "critica": 1.0}


def _distancia_haversine(lat1, lon1, lat2, lon2) -> float:
    if None in (lat1, lon1, lat2, lon2):
        return 9999.0
    r = 6371.0
    lat1, lon1, lat2, lon2 = map(radians, [lat1, lon1, lat2, lon2])
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = sin(dlat / 2) ** 2 + cos(lat1) * cos(lat2) * sin(dlon / 2) ** 2
    return 2 * r * asin(sqrt(a))


class AssignmentService:
    def __init__(self, db: Session):
        self.db = db
        self.repo = AssignmentRepository(db)
        self.incidents = IncidentRepository(db)

    def _score(
        self,
        distancia_km: float,
        radio_cobertura: float,
        tecnicos_disponibles: int,
        calificacion: float,
        prioridad: str,
    ) -> float:
        if distancia_km > radio_cobertura:
            distancia_norm = max(0.0, 1 - (distancia_km / (radio_cobertura * 3 + 1)))
        else:
            distancia_norm = 1 - (distancia_km / (radio_cobertura + 1))
        disponibilidad_norm = min(1.0, tecnicos_disponibles / 3)
        calificacion_norm = max(0.0, min(1.0, calificacion / 5.0))
        prioridad_norm = PRIORIDAD_FACTOR.get(prioridad, 0.8)

        return round(
            PESO_DISTANCIA * distancia_norm
            + PESO_DISPONIBILIDAD * disponibilidad_norm
            + PESO_CALIFICACION * calificacion_norm
            + PESO_PRIORIDAD * prioridad_norm,
            4,
        )

    def proponer(self, incidente_id: int, top: int = 3) -> list[PropuestaAsignacion]:
        inc = self.incidents.get(incidente_id)
        if not inc:
            raise BusinessRuleError("Incidente no encontrado")

        propuestas: list[PropuestaAsignacion] = []
        for t in self.repo.talleres_activos():
            tecnicos = self.repo.tecnicos_disponibles(t.id)
            distancia = _distancia_haversine(inc.latitud, inc.longitud, t.latitud, t.longitud)
            score = self._score(
                distancia_km=distancia,
                radio_cobertura=t.radio_cobertura_km or 10,
                tecnicos_disponibles=len(tecnicos),
                calificacion=t.metricas.calificacion_promedio if t.metricas else 0.0,
                prioridad=inc.prioridad,
            )
            mejor_tec = max(tecnicos, key=lambda x: x.calificacion_promedio, default=None)
            propuestas.append(
                PropuestaAsignacion(
                    taller_id=t.id,
                    taller_nombre=t.nombre,
                    tecnico_id=mejor_tec.id if mejor_tec else None,
                    tecnico_nombre=mejor_tec.usuario.nombre_completo if mejor_tec else None,
                    distancia_km=round(distancia, 2) if distancia < 9999 else None,
                    score=score,
                    tiempo_estimado_min=int(distancia * 2.5) if distancia < 9999 else None,
                    motivo=f"Score heurístico (distancia, disponibilidad, calificación, prioridad)",
                )
            )

        propuestas.sort(key=lambda p: p.score, reverse=True)
        return propuestas[:top]
