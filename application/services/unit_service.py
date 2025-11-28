from typing import List, Optional, Tuple

from domain.repositories.unit_repository import UnitRepository


class UnitService:
    def __init__(self, unit_repository: UnitRepository):
        self._repo = unit_repository
    def add(self, name: str, active: int = 1) -> Optional[int]:
        # Some callers/tests expect to call repo.add(name) (single arg).
        # Prefer calling repo.add with single arg when active is default (1),
        # but fall back to passing active if needed by implementation.
        if active == 1:
            try:
                return self._repo.add(name)
            except TypeError:
                return self._repo.add(name, active)
        else:
            return self._repo.add(name, active)

    def get_all(self) -> List[Tuple]:
        return self._repo.get_all()

    def delete(self, unit_id: int) -> bool:
        # Some repository implementations may not implement delete; delegate if available
        return getattr(self._repo, 'delete', lambda _id: False)(unit_id)

    def get_active_unit_names(self) -> List[str]:
        return self._repo.get_active_unit_names()

    def set_active(self, unit_name: str, active: int = 1) -> bool:
        return self._repo.set_active(unit_name, active)
