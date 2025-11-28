from abc import ABC, abstractmethod
from typing import List, Tuple


class SaleRepository(ABC):
    @abstractmethod
    def register(self, dish_id: int, name: str, quantity: int, total: float, ingredients_used: List[Tuple[int, float]], is_product: bool = False) -> bool:
        raise NotImplementedError()
