"""Sistema declarativo de permisos por rol."""
from typing import Iterable

from fastapi import Depends

from app.core.dependencies import get_current_active_user
from app.core.exceptions import ForbiddenError


def require_roles(*roles: str):
    """Permite el acceso solo a usuarios cuyo rol pertenece a la lista."""
    allowed = set(roles)

    def _checker(current_user=Depends(get_current_active_user)):
        rol_nombre = current_user.rol.nombre if current_user.rol else None
        if rol_nombre not in allowed:
            raise ForbiddenError(f"Se requiere rol: {', '.join(allowed)}")
        return current_user

    return _checker


def require_permissions(*codes: str):
    """Permite el acceso solo a usuarios cuyo rol posee TODOS los permisos indicados."""
    needed = set(codes)

    def _checker(current_user=Depends(get_current_active_user)):
        if not current_user.rol:
            raise ForbiddenError("Usuario sin rol asignado")
        permisos: Iterable = {p.codigo for p in current_user.rol.permisos}
        if not needed.issubset(permisos):
            faltantes = needed - permisos
            raise ForbiddenError(f"Faltan permisos: {', '.join(sorted(faltantes))}")
        return current_user

    return _checker
