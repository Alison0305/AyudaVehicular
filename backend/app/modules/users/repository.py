"""Acceso a datos de usuarios."""
from sqlalchemy.orm import Session

from app.modules.users.model import Usuario


class UserRepository:
    def __init__(self, db: Session):
        self.db = db

    def get(self, user_id: int) -> Usuario | None:
        return self.db.get(Usuario, user_id)

    def get_by_username(self, username: str) -> Usuario | None:
        return self.db.query(Usuario).filter(Usuario.username == username).first()

    def get_by_email(self, email: str) -> Usuario | None:
        return self.db.query(Usuario).filter(Usuario.email == email).first()

    def list(self, skip: int = 0, limit: int = 100, q: str | None = None, rol_id: int | None = None) -> list[Usuario]:
        query = self.db.query(Usuario)
        if q:
            like = f"%{q.lower()}%"
            query = query.filter(
                (Usuario.username.ilike(like))
                | (Usuario.email.ilike(like))
                | (Usuario.nombres.ilike(like))
                | (Usuario.apellidos.ilike(like))
            )
        if rol_id is not None:
            query = query.filter(Usuario.rol_id == rol_id)
        return query.order_by(Usuario.id.desc()).offset(skip).limit(limit).all()

    def create(self, **fields) -> Usuario:
        u = Usuario(**fields)
        self.db.add(u)
        self.db.commit()
        self.db.refresh(u)
        return u

    def update(self, user: Usuario, **fields) -> Usuario:
        for k, v in fields.items():
            if v is not None:
                setattr(user, k, v)
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        return user

    def deactivate(self, user: Usuario) -> Usuario:
        user.activo = False
        self.db.add(user)
        self.db.commit()
        return user
