"""Punto de entrada de la aplicación FastAPI."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.db.base import import_all_models
from app.modules.audit.router import router as audit_router
from app.modules.auth.router import router as auth_router
from app.modules.communications.router import router as comm_router
from app.modules.incidents.router import router as incidents_router
from app.modules.intelligent_assignment.router import router as assignment_router
from app.modules.payments.router import router as payments_router
from app.modules.profiles.router import router as profiles_router
from app.modules.reports.router import router as reports_router
from app.modules.requests.router import router as requests_router
from app.modules.roles_permissions.router import router as roles_router
from app.modules.users.router import router as users_router
from app.modules.vehicles.router import router as vehicles_router
from app.modules.workshops.router import router as workshops_router

import_all_models()

app = FastAPI(
    title=settings.PROJECT_NAME,
    version="1.0.0",
    description="Sistema de Información para la Gestión Inteligente de Emergencias Vehiculares y Asignación de Talleres",
    openapi_url=f"{settings.API_V1_PREFIX}/openapi.json",
    docs_url=f"{settings.API_V1_PREFIX}/docs",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.BACKEND_CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/", tags=["Salud"])
def health():
    return {"status": "ok", "service": settings.PROJECT_NAME}


api_prefix = settings.API_V1_PREFIX

app.include_router(auth_router, prefix=api_prefix)
app.include_router(profiles_router, prefix=api_prefix)
app.include_router(users_router, prefix=api_prefix)
app.include_router(roles_router, prefix=api_prefix)
app.include_router(audit_router, prefix=api_prefix)
app.include_router(vehicles_router, prefix=api_prefix)
app.include_router(incidents_router, prefix=api_prefix)
app.include_router(workshops_router, prefix=api_prefix)
app.include_router(requests_router, prefix=api_prefix)
app.include_router(assignment_router, prefix=api_prefix)
app.include_router(comm_router, prefix=api_prefix)
app.include_router(payments_router, prefix=api_prefix)
app.include_router(reports_router, prefix=api_prefix)
