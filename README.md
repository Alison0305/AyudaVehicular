# AyudaVehicular

**Sistema de Información para la Gestión Inteligente de Emergencias Vehiculares y Asignación de Talleres.**

Sistema web administrativo modular construido por casos de uso con:

- **Backend:** FastAPI + SQLAlchemy + Alembic + PostgreSQL + JWT
- **Frontend:** Angular 18 (standalone components, signals, reactive forms)
- **Sin Docker** — instalación nativa en Windows / Linux / macOS
- **Idioma:** español
- **Diseño:** SaaS administrativo, sidebar dinámico por rol

---

## 1. Estructura del proyecto

```
AyudaVehicular/
├── backend/                 # API FastAPI
│   ├── app/
│   │   ├── core/            # config, security, dependencies, permissions, exceptions
│   │   ├── db/              # base SQLAlchemy + sesión
│   │   └── modules/         # un paquete por caso de uso
│   │       ├── auth/                    # CU2 - login, JWT, recuperación
│   │       ├── users/                   # CU1 - gestión de usuarios
│   │       ├── profiles/                # CU3 - perfil personal
│   │       ├── roles_permissions/       # CU4 - roles y permisos
│   │       ├── audit/                   # CU6 - bitácora
│   │       ├── vehicles/                # CU7 - vehículos
│   │       ├── incidents/               # CU8 - emergencias + IA
│   │       ├── requests/                # CU9 - solicitudes/asignaciones
│   │       ├── workshops/               # CU10 - talleres y técnicos
│   │       ├── communications/          # mensajes y notificaciones
│   │       ├── payments/                # pagos, comisiones, calificaciones
│   │       ├── intelligent_assignment/  # motor heurístico
│   │       └── reports/                 # CU5 - reportes
│   ├── alembic/             # migraciones
│   └── requirements.txt
└── frontend/                # SPA Angular
    └── src/app/
        ├── core/            # guards, interceptors, services
        ├── layout/          # dashboard-layout, header, sidebar
        ├── shared/          # modelos y componentes
        └── features/        # un módulo por caso de uso
```

Cada módulo backend respeta la división **router / service / repository / schemas / model** para mantener separadas validación, reglas de negocio y persistencia.

---

## 2. Modelo de datos (entidades implementadas)

| Dominio | Tablas |
|---|---|
| Acceso y seguridad | `rol`, `permiso`, `rol_permiso`, `usuario`, `recuperacion_password`, `bitacora` |
| Talleres | `talleres`, `tecnicos`, `taller_servicio`, `metricas_taller` |
| Vehículos / incidentes | `vehiculo`, `incidente`, `evidencias`, `historial_incidente`, `revision_incidente` |
| Asignación / atención | `asignaciones`, `historial_asignacion` |
| Comunicación / pagos | `comunicacion`, `pagos`, `comision_taller`, `calificaciones` |

Todas las restricciones del enunciado (combustible permitido, año del vehículo, prioridad/categoría/estado de incidente, canal, confianza IA 0-1, estados de asignación, métodos/estados de pago, puntaje 1-5, etc.) están implementadas a nivel **CHECK** en PostgreSQL **y** en validadores Pydantic.

---

## 3. Roles y sidebar dinámico

El sidebar se construye en `frontend/src/app/core/services/sidebar.service.ts` según el rol del usuario autenticado:

- **Administrador**: Inicio, Usuarios, Perfil, Roles y permisos, Reportes, Bitácora, Talleres y técnicos, Incidentes, Solicitudes, Comunicación, Pagos.
- **Taller**: Inicio, Perfil, Solicitudes, Taller y técnicos, Comunicación, Historial.
- **Técnico**: Inicio, Perfil, Solicitudes asignadas, Comunicación.
- **Cliente**: Inicio, Perfil, Vehículos, Reportar emergencia, Mis solicitudes, Historial, Pagos.

Las rutas del frontend están protegidas con `authGuard` y `roleGuard`. El backend valida permisos con `require_roles(...)` y `require_permissions(...)` desde `app/core/permissions.py`.

---

## 4. Backend — instalación y ejecución

### Requisitos
- Python 3.11+
- PostgreSQL 14+ (con una base de datos creada, por ejemplo `ayuda_vehicular`)

### Pasos

```bash
cd backend

# 1. Entorno virtual
python -m venv .venv
# Windows
.venv\Scripts\activate
# Linux/macOS
source .venv/bin/activate

# 2. Dependencias
pip install -r requirements.txt

# 3. Variables de entorno
copy .env.example .env       # Windows
# cp .env.example .env       # Linux/macOS
# Edita POSTGRES_USER, POSTGRES_PASSWORD, POSTGRES_DB y JWT_SECRET_KEY
```

### Crear esquema y datos iniciales

Usa **una** de las dos opciones:

**Opción A — Alembic (recomendado en producción):**
```bash
alembic revision --autogenerate -m "esquema inicial"
alembic upgrade head
python -m app.seed
```

**Opción B — Script integrado (rápido para desarrollo):**
```bash
python -m app.seed
```
El comando crea el esquema con `Base.metadata.create_all()` la primera vez, y siembra:
- Permisos base
- Roles: `Administrador`, `Cliente`, `Taller`, `Tecnico`
- Usuario administrador inicial:
  - **Usuario:** `admin`
  - **Contraseña:** `Admin123!`

### Ejecutar la API

```bash
uvicorn app.main:app --reload --port 8000
```

- API base: `http://localhost:8000`
- Documentación Swagger: `http://localhost:8000/api/v1/docs`

---

## 5. Frontend — instalación y ejecución

### Requisitos
- Node.js 20+
- Angular CLI (`npm i -g @angular/cli@18`) — opcional

### Pasos

```bash
cd frontend
npm install
npm start
```

La aplicación queda disponible en `http://localhost:4200`. Apunta por defecto al backend en `http://localhost:8000/api/v1` (configurable en `src/environments/environment.ts`).

### Login inicial

| Usuario | Contraseña | Rol |
|---|---|---|
| `admin` | `Admin123!` | Administrador |

Desde el panel del administrador puedes crear usuarios `Cliente`, `Taller` y `Tecnico` para probar el comportamiento del sidebar dinámico.

---

## 6. Endpoints principales (prefijo `/api/v1`)

| CU | Endpoint base | Descripción |
|---|---|---|
| CU2 | `POST /auth/login`, `POST /auth/logout`, `GET /auth/me` | Autenticación JWT y sesión |
| CU2 | `POST /auth/recuperar-password`, `POST /auth/reset-password` | Recuperación de contraseña |
| CU1 | `/usuarios` | CRUD de usuarios (admin) + auto-registro de cliente |
| CU3 | `/perfil` | Mi perfil + cambio de contraseña |
| CU4 | `/roles-permisos/roles`, `/roles-permisos/permisos` | Gestión de roles y permisos |
| CU6 | `/bitacora` | Listado filtrado de bitácora |
| CU7 | `/vehiculos` | Vehículos del cliente, validación de propiedad |
| CU8 | `/incidentes` | Emergencias, evidencias, revisión manual, historial |
| CU9 | `/solicitudes` | Asignaciones, transición de estados, historial, notificaciones |
| CU10 | `/talleres`, `/talleres/tecnicos`, `/talleres/{id}/servicios` | Talleres, técnicos y servicios |
| CU5 | `/reportes/incidentes \| tiempos-respuesta \| pagos \| talleres \| general` | Reportes |
| — | `/asignacion-inteligente/incidente/{id}` | Motor heurístico de propuesta |
| — | `/comunicaciones` | Mensajes y notificaciones |
| — | `/pagos`, `/pagos/calificaciones` | Pagos, comisiones y calificaciones |

---

## 7. Motor de asignación inteligente

`app/modules/intelligent_assignment/service.py` implementa una heurística inicial que pondera:

- Distancia geográfica (Haversine) frente al radio de cobertura del taller.
- Disponibilidad de técnicos.
- Calificación promedio del taller.
- Prioridad del incidente.

La arquitectura está preparada para reemplazar la heurística por un modelo de Machine Learning sin tocar los routers.

---

## 8. Reglas de negocio implementadas

- Email y `username` únicos en `usuario`.
- Placa única en `vehiculo` y validación de combustible/año.
- Usuario inactivo no puede iniciar sesión (validado en `auth/service.py` y `dependencies.py`).
- Contraseñas hasheadas con bcrypt.
- Categoría, prioridad, estado y canal de incidentes restringidos a valores válidos (CHECK + Pydantic).
- Confianza IA siempre entre 0 y 1; `< 0.6` marca el incidente para revisión manual y crea `revision_incidente`.
- Disponibilidad de técnico y estado operativo de taller restringidos.
- Estados y modos de asignación restringidos; transiciones controladas por el `RequestService`.
- Tipo y estado de comunicación restringidos.
- Método y estado de pago restringidos; comisión de plataforma calculada al registrar el pago.
- Puntaje de calificación entre 1 y 5; sólo asignaciones completadas pueden calificarse.
- Cada acción sensible escribe en la `bitacora`; los cambios de estado de incidentes y asignaciones generan **historial** independiente.

---

## 9. Próximos pasos sugeridos

- Reemplazar evidencias por almacenamiento en S3/MinIO con firmas pre-firmadas.
- Integrar un proveedor real (Stripe/Mercado Pago) en `payments`.
- Sustituir `notificaciones` internas por WebSockets / push.
- Reemplazar el motor heurístico por un modelo entrenado con datos reales.
- Añadir tests unitarios y de integración con `pytest` + `httpx`.
