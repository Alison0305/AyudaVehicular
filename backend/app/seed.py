"""Script de inicialización: crea esquemas, roles base, permisos y usuario admin.

Ejecutar:
    python -m app.seed
"""
from sqlalchemy import inspect

from app.core.security import hash_password
from app.db.base import Base, import_all_models
from app.db.session import SessionLocal, engine
from app.modules.roles_permissions.model import Permiso, Rol
from app.modules.users.model import Usuario

PERMISOS_BASE = [
    ("usuarios.gestionar", "Gestionar usuarios", "users"),
    ("roles.gestionar", "Gestionar roles y permisos", "roles_permissions"),
    ("bitacora.consultar", "Consultar bitácora", "audit"),
    ("vehiculos.gestionar", "Gestionar vehículos propios", "vehicles"),
    ("incidentes.reportar", "Reportar incidentes", "incidents"),
    ("incidentes.gestionar", "Gestionar incidentes", "incidents"),
    ("solicitudes.gestionar", "Gestionar solicitudes/asignaciones", "requests"),
    ("talleres.gestionar", "Gestionar talleres y técnicos", "workshops"),
    ("reportes.consultar", "Consultar reportes", "reports"),
    ("comunicaciones.usar", "Usar comunicaciones", "communications"),
    ("pagos.gestionar", "Gestionar pagos", "payments"),
]

ROLES = {
    "Administrador": [c for c, _, _ in PERMISOS_BASE],
    "Cliente": [
        "vehiculos.gestionar",
        "incidentes.reportar",
        "comunicaciones.usar",
    ],
    "Taller": [
        "solicitudes.gestionar",
        "talleres.gestionar",
        "comunicaciones.usar",
    ],
    "Tecnico": [
        "solicitudes.gestionar",
        "comunicaciones.usar",
    ],
}


def crear_esquema_si_falta() -> None:
    """Crea las tablas si la base aún no las tiene (para entornos sin Alembic)."""
    inspector = inspect(engine)
    if not inspector.has_table("usuario"):
        Base.metadata.create_all(bind=engine)
        print("[seed] Esquema creado con SQLAlchemy create_all().")


def seed():
    import_all_models()
    crear_esquema_si_falta()
    db = SessionLocal()
    try:
        permisos_por_codigo: dict[str, Permiso] = {}
        for codigo, descripcion, modulo in PERMISOS_BASE:
            existing = db.query(Permiso).filter(Permiso.codigo == codigo).first()
            if existing:
                permisos_por_codigo[codigo] = existing
                continue
            p = Permiso(codigo=codigo, descripcion=descripcion, modulo=modulo)
            db.add(p)
            db.flush()
            permisos_por_codigo[codigo] = p

        for nombre_rol, codigos in ROLES.items():
            rol = db.query(Rol).filter(Rol.nombre == nombre_rol).first()
            if not rol:
                rol = Rol(nombre=nombre_rol, descripcion=f"Rol {nombre_rol}")
                db.add(rol)
                db.flush()
            rol.permisos = [permisos_por_codigo[c] for c in codigos if c in permisos_por_codigo]

        rol_admin = db.query(Rol).filter(Rol.nombre == "Administrador").first()
        admin = db.query(Usuario).filter(Usuario.username == "admin").first()
        if not admin:
            admin = Usuario(
                username="admin",
                email="admin@ayudavehicular.local",
                password_hash=hash_password("Admin123!"),
                nombres="Administrador",
                apellidos="del Sistema",
                telefono="70000000",
                activo=True,
                rol_id=rol_admin.id if rol_admin else None,
            )
            db.add(admin)

        db.commit()
        print("[seed] Roles, permisos y usuario admin listos.")
        print("[seed] Usuario inicial -> usuario: admin  contraseña: Admin123!")
    finally:
        db.close()


if __name__ == "__main__":
    seed()
