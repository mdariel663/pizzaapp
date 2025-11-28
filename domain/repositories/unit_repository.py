from abc import ABC, abstractmethod
from typing import List, Optional, Tuple

from domain.entities.unit import Unit


class UnitRepository(ABC):
    @abstractmethod
    def add(self, name: str, active: int = 1) -> Optional[int]:
        raise NotImplementedError()

    @abstractmethod
    def get_all(self) -> List[Tuple]:
        raise NotImplementedError()

    @abstractmethod
    def get_active_unit_names(self) -> List[str]:
        raise NotImplementedError()

    @abstractmethod
    def set_active(self, unit_name: str, active: int = 1) -> bool:
        raise NotImplementedError()
