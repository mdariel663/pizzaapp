from typing import Optional

from domain.repositories.user_repository import UserRepository
from domain.entities.user import User as DomainUser


class UserService:
    """Application service (use-cases) for users. Depends on abstract repository (injected)."""

    def __init__(self, user_repository: UserRepository):
        self._repo = user_repository

    def check_login(self, username: str, password: str) -> bool:
        return self._repo.check_login(username, password)

    def create(self, username: str, password: str, role: str) -> Optional[int]:
        user = DomainUser(id=None, username=username, password=password, role=role)
        return self._repo.create(user)

    def get_role(self, username: str) -> Optional[str]:
        return self._repo.get_role(username)
