from abc import ABC, abstractmethod
from typing import Optional


class UserService(ABC):
    @abstractmethod
    def check_login(self, username: str, password: str) -> bool:
        raise NotImplementedError()

    @abstractmethod
    def create(self, username: str, password: str, role: str) -> Optional[int]:
        raise NotImplementedError()
    
    @abstractmethod
    def get_role(self, username: str) -> Optional[str]:
        raise NotImplementedError()
