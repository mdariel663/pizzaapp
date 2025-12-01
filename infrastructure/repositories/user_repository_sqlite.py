from typing import Optional

from domain.repositories.user_repository import UserRepository
from domain.entities.user import User as DomainUser
from models.user import User as RawUserModel
from modules.models.abs.database import DatabaseManager


class SQLiteUserRepository(UserRepository):
    """Infrastructure adapter using the existing `models.user.User` implementation.

    This keeps backward compatibility while moving business logic to the domain layer.
    """

    def __init__(self, db: DatabaseManager):
        self._raw = RawUserModel(db)

    def check_login(self, username: str, password: str) -> bool:
        return self._raw.check_login(username, password)

    def create(self, user: DomainUser) -> Optional[int]:
        # The existing model returns None on successful insert (no id), keep the behavior.
        return self._raw.create(user.username, user.password, user.role)

    def get_role(self, username: str) -> Optional[str]:
        return self._raw.get_role(username)

    # Compatibility helpers used by application layer
    def get_by_username(self, username: str):
        try:
            cur = self._raw.db
            row = cur.fetchone("SELECT id, username, password, role FROM users WHERE username=?", (username,))
            return tuple(row) if row else None
        except Exception:
            return None

    def add(self, username: str, password: str, role: str) -> Optional[int]:
        try:
            cur = self._raw.db
            return cur.execute("INSERT INTO users (username, password, role) VALUES (?, ?, ?)", (username, password, role))
        except Exception:
            return None

    def get_by_id(self, user_id: int):
        try:
            cur = self._raw.db
            row = cur.fetchone("SELECT id, username, password, role FROM users WHERE id=?", (user_id,))
            return tuple(row) if row else None
        except Exception:
            return None
