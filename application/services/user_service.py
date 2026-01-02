from typing import Optional

from domain.repositories.user_repository import UserRepository
from domain.entities.user import User as DomainUser


class UserService:
    """Application service (use-cases) for users. Depends on abstract repository (injected)."""

    def __init__(self, user_repository: UserRepository):
        self._repo = user_repository
        self.current_user_id = None

    def check_login(self, username: str, password: str) -> bool:
        user = self._repo.get_by_username(username)
        if not user:
            return False
        # user tuple: (id, username, password_hash, role)
        stored_hash = user[2]
        from application.services.user_service import (
            check_password,
        )  # allow patching in tests

        if check_password(password, stored_hash):
            self.current_user_id = user[0]
            return True
        return False

    def add(self, username: str, password: str, role: str) -> Optional[int]:
        from application.services.user_service import (
            hash_password,
        )  # allow patching in tests

        pwd_hash = hash_password(password)
        return self._repo.add(username, pwd_hash, role)

    def create(self, username: str, password: str, role: str) -> Optional[int]:
        # Create domain user and delegate to repository create(user)
        user = DomainUser(id=None, username=username, password=password, role=role)
        return self._repo.create(user)

    def get_role(self, username: Optional[str] = None) -> Optional[str]:
        if username:
            return self._repo.get_role(username)
        if not self.current_user_id:
            return None
        user = self._repo.get_by_id(self.current_user_id)
        if not user:
            return None
        return user[3] if len(user) > 3 else None


# Simple password helpers — tests patch these names directly
def hash_password(password: str) -> str:
    return password


def check_password(password: str, hashed: str) -> bool:
    return password == hashed
