export interface Usuario {
  id: number;
  username: string;
  email: string;
  nombres: string;
  apellidos: string;
  telefono?: string | null;
  documento?: string | null;
  direccion?: string | null;
  activo: boolean;
  rol_id?: number | null;
  rol_nombre?: string | null;
  ultimo_login?: string | null;
  creado_en: string;
}

export interface Permiso {
  id: number;
  codigo: string;
  descripcion?: string | null;
  modulo?: string | null;
}

export interface Rol {
  id: number;
  nombre: string;
  descripcion?: string | null;
  permisos: Permiso[];
}

export interface Vehiculo {
  id: number;
  propietario_id: number;
  placa: string;
  marca: string;
  modelo: string;
  anio: number;
  color?: string | null;
  combustible: string;
  kilometraje?: number | null;
  activo: boolean;
}

export interface EvidenciaIncidente {
  id?: number;
  tipo: string;
  url: string;
  descripcion?: string | null;
}

export interface HistorialIncidente {
  id: number;
  estado_anterior: string | null;
  estado_nuevo: string;
  comentario: string | null;
  creado_en: string;
}

export interface Incidente {
  id: number;
  vehiculo_id: number;
  reportado_por_id: number;
  titulo: string;
  descripcion?: string | null;
  categoria: string;
  prioridad: string;
  estado: string;
  canal_origen: string;
  latitud?: number | null;
  longitud?: number | null;
  direccion_referencia?: string | null;
  confianza_ia?: number | null;
  requiere_revision_manual: boolean;
  transcripcion_audio?: string | null;
  evidencias: EvidenciaIncidente[];
  historial: HistorialIncidente[];
  creado_en: string;
}

export interface Taller {
  id: number;
  nombre: string;
  email: string;
  telefono?: string | null;
  direccion?: string | null;
  estado_operativo: string;
  latitud?: number | null;
  longitud?: number | null;
  radio_cobertura_km: number;
}

export interface Tecnico {
  id: number;
  usuario_id: number;
  taller_id: number;
  especialidad?: string | null;
  experiencia_anios: number;
  disponibilidad: string;
  calificacion_promedio: number;
}

export interface Asignacion {
  id: number;
  incidente_id: number;
  taller_id: number;
  tecnico_id?: number | null;
  estado: string;
  modo: string;
  score_asignacion?: number | null;
  tiempo_estimado_min?: number | null;
  distancia_km?: number | null;
  motivo_rechazo?: string | null;
  creado_en: string;
}

export interface Comunicacion {
  id: number;
  remitente_id?: number | null;
  destinatario_id?: number | null;
  tipo: string;
  estado: string;
  asunto?: string | null;
  mensaje: string;
  leido: boolean;
  creado_en: string;
}

export interface Pago {
  id: number;
  asignacion_id: number;
  monto: number;
  metodo: string;
  estado: string;
  referencia_externa?: string | null;
  creado_en: string;
}

export interface Bitacora {
  id: number;
  usuario_id: number | null;
  accion: string;
  modulo: string;
  descripcion: string | null;
  ip_origen: string | null;
  user_agent: string | null;
  creado_en: string;
}

export interface ReporteGeneral {
  incidentes: {
    total: number;
    por_estado: Record<string, number>;
    por_categoria: Record<string, number>;
    por_prioridad: Record<string, number>;
    requieren_revision: number;
  };
  tiempos: {
    total_asignaciones_completadas: number;
    tiempo_promedio_min: number;
    tiempo_minimo_min: number | null;
    tiempo_maximo_min: number | null;
  };
  pagos: {
    total_pagado: number;
    total_pendiente: number;
    total_fallidos: number;
    pagos_por_metodo: Record<string, number>;
  };
  talleres: {
    total_talleres: number;
    activos: number;
    suspendidos: number;
    inactivos: number;
    asignaciones_promedio: number;
  };
}
