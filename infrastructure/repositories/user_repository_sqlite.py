from typing import Optional

from domain.repositories.user_repository import UserRepository
from domain.entities.user import User as DomainUser
from models.user import User as RawUserModel


class SQLiteUserRepository(UserRepository):
    """Infrastructure adapter using the existing `models.user.User` implementation.

    This keeps backward compatibility while moving business logic to the domain layer.
    """

    def __init__(self, db):
        self._raw = RawUserModel(db)

    def check_login(self, username: str, password: str) -> bool:
        return self._raw.check_login(username, password)

    def create(self, user: DomainUser) -> Optional[int]:
        # The existing model returns None on successful insert (no id), keep the behavior.
        return self._raw.create(user.username, user.password, user.role)

    def get_role(self, username: str) -> Optional[str]:
        return self._raw.get_role(username)
