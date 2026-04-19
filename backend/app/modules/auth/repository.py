"""Acceso a datos para autenticación."""
from datetime import datetime, timedelta, timezone
from secrets import token_urlsafe

from sqlalchemy.orm import Session

from app.modules.users.model import RecuperacionPassword, Usuario


class AuthRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_user_by_username_or_email(self, identifier: str) -> Usuario | None:
        return (
            self.db.query(Usuario)
            .filter((Usuario.username == identifier) | (Usuario.email == identifier))
            .first()
        )

    def get_user_by_email(self, email: str) -> Usuario | None:
        return self.db.query(Usuario).filter(Usuario.email == email).first()

    def update_last_login(self, user: Usuario) -> None:
        user.ultimo_login = datetime.now(timezone.utc)
        self.db.add(user)
        self.db.commit()

    def create_recovery_token(self, user: Usuario, ttl_minutes: int = 30) -> RecuperacionPassword:
        rec = RecuperacionPassword(
            usuario_id=user.id,
            token=token_urlsafe(48),
            expira_en=datetime.now(timezone.utc) + timedelta(minutes=ttl_minutes),
        )
        self.db.add(rec)
        self.db.commit()
        self.db.refresh(rec)
        return rec

    def get_valid_recovery(self, token: str) -> RecuperacionPassword | None:
        rec = (
            self.db.query(RecuperacionPassword)
            .filter(RecuperacionPassword.token == token, RecuperacionPassword.usado.is_(False))
            .first()
        )
        if not rec or rec.expira_en < datetime.now(timezone.utc):
            return None
        return rec

    def mark_recovery_used(self, rec: RecuperacionPassword) -> None:
        rec.usado = True
        self.db.add(rec)
        self.db.commit()

    def update_password(self, user: Usuario, new_hash: str) -> None:
        user.password_hash = new_hash
        self.db.add(user)
        self.db.commit()
