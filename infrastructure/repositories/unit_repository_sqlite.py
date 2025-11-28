from typing import Optional, List, Tuple

from domain.repositories.unit_repository import UnitRepository
from models.unit import Unit as RawUnitModel


class SQLiteUnitRepository(UnitRepository):
    def __init__(self, db):
        self._raw = RawUnitModel(db)

    def add(self, name: str, active: int = 1) -> Optional[int]:
        return self._raw.add(name, active)

    def get_all(self) -> List[Tuple]:
        return self._raw.get_all()

    def get_active_unit_names(self) -> List[str]:
        return self._raw.get_active_unit_names()

    def set_active(self, unit_name: str, active: int = 1) -> bool:
        return self._raw.set_active(unit_name, active)
