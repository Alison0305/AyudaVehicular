"""Reglas de negocio del módulo de autenticación."""
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.exceptions import BusinessRuleError, NotFoundError, UnauthorizedError
from app.core.security import create_access_token, hash_password, verify_password
from app.modules.audit.service import AuditService
from app.modules.auth.repository import AuthRepository
from app.modules.auth.schemas import (
    AuthenticatedUser,
    LoginRequest,
    PasswordRecoveryRequest,
    PasswordResetRequest,
    TokenResponse,
)


class AuthService:
    def __init__(self, db: Session):
        self.db = db
        self.repo = AuthRepository(db)
        self.audit = AuditService(db)

    def login(self, payload: LoginRequest, ip: str | None = None, ua: str | None = None) -> TokenResponse:
        user = self.repo.get_user_by_username_or_email(payload.username)
        if not user:
            raise UnauthorizedError("Usuario o contraseña incorrectos")
        if not verify_password(payload.password, user.password_hash):
            raise UnauthorizedError("Usuario o contraseña incorrectos")
        if not user.activo:
            raise UnauthorizedError("Usuario inactivo. Contacte al administrador")

        rol_nombre = user.rol.nombre if user.rol else None
        permisos = sorted({p.codigo for p in user.rol.permisos}) if user.rol else []

        token = create_access_token(
            subject=user.id,
            extra_claims={"rol": rol_nombre, "username": user.username},
        )
        self.repo.update_last_login(user)
        self.audit.log(
            usuario_id=user.id,
            accion="LOGIN",
            modulo="auth",
            descripcion=f"Inicio de sesión exitoso de {user.username}",
            ip=ip,
            ua=ua,
        )

        return TokenResponse(
            access_token=token,
            expires_in_minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES,
            user=AuthenticatedUser(
                id=user.id,
                username=user.username,
                email=user.email,
                nombre_completo=user.nombre_completo,
                rol=rol_nombre,
                permisos=permisos,
                ultimo_login=user.ultimo_login,
            ),
        )

    def logout(self, user_id: int, ip: str | None = None, ua: str | None = None) -> None:
        self.audit.log(
            usuario_id=user_id,
            accion="LOGOUT",
            modulo="auth",
            descripcion="Cierre de sesión",
            ip=ip,
            ua=ua,
        )

    def request_password_recovery(self, payload: PasswordRecoveryRequest) -> dict:
        user = self.repo.get_user_by_email(payload.email)
        if not user:
            return {"detail": "Si el email existe se enviará un enlace de recuperación"}
        rec = self.repo.create_recovery_token(user)
        self.audit.log(
            usuario_id=user.id,
            accion="SOLICITUD_RECUPERACION",
            modulo="auth",
            descripcion=f"Token generado: {rec.token[:6]}…",
        )
        return {"detail": "Token de recuperación generado", "token": rec.token}

    def reset_password(self, payload: PasswordResetRequest) -> dict:
        rec = self.repo.get_valid_recovery(payload.token)
        if not rec:
            raise BusinessRuleError("Token inválido o expirado")
        user = self.db.get(__import__("app.modules.users.model", fromlist=["Usuario"]).Usuario, rec.usuario_id)
        if not user:
            raise NotFoundError("Usuario asociado al token no encontrado")
        self.repo.update_password(user, hash_password(payload.nueva_password))
        self.repo.mark_recovery_used(rec)
        self.audit.log(usuario_id=user.id, accion="RESET_PASSWORD", modulo="auth", descripcion="Contraseña restablecida")
        return {"detail": "Contraseña actualizada"}

    @staticmethod
    def to_authenticated_user(user) -> AuthenticatedUser:
        rol_nombre = user.rol.nombre if user.rol else None
        permisos = sorted({p.codigo for p in user.rol.permisos}) if user.rol else []
        return AuthenticatedUser(
            id=user.id,
            username=user.username,
            email=user.email,
            nombre_completo=user.nombre_completo,
            rol=rol_nombre,
            permisos=permisos,
            ultimo_login=user.ultimo_login,
        )
