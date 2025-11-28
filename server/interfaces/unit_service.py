from abc import ABC, abstractmethod
from typing import List, Tuple, Optional


class UnitService(ABC):
    @abstractmethod
    def get_active_unit_names(self) -> List[str]:
        raise NotImplementedError()

    @abstractmethod
    def get_all(self) -> List[Tuple]:
        raise NotImplementedError()

    @abstractmethod
    def add(self, name: str, active: int = 1) -> Optional[int]:
        raise NotImplementedError()

    @abstractmethod
    def set_active(self, name: str, active: int = 1) -> bool:
        raise NotImplementedError()
