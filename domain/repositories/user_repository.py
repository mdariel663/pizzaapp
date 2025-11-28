from abc import ABC, abstractmethod
from typing import Optional

from domain.entities.user import User


class UserRepository(ABC):
    @abstractmethod
    def check_login(self, username: str, password: str) -> bool:
        raise NotImplementedError()

    @abstractmethod
    def create(self, user: User) -> Optional[int]:
        raise NotImplementedError()

    @abstractmethod
    def get_role(self, username: str) -> Optional[str]:
        raise NotImplementedError()
