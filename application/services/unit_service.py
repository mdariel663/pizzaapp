from typing import List, Optional, Tuple

from domain.repositories.unit_repository import UnitRepository


class UnitService:
    def __init__(self, unit_repository: UnitRepository):
        self._repo = unit_repository

    def add(self, name: str, active: int = 1) -> Optional[int]:
        return self._repo.add(name, active)

    def get_all(self) -> List[Tuple]:
        return self._repo.get_all()

    def get_active_unit_names(self) -> List[str]:
        return self._repo.get_active_unit_names()

    def set_active(self, unit_name: str, active: int = 1) -> bool:
        return self._repo.set_active(unit_name, active)
