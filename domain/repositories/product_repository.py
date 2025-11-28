from abc import ABC, abstractmethod
from typing import List, Optional, Tuple

from domain.entities.product import Product


class ProductRepository(ABC):
    @abstractmethod
    def add(self, name: str, quantity: float, unit: str, cost_per_unit: float, sellable: int = 0) -> Optional[int]:
        raise NotImplementedError()

    @abstractmethod
    def get_all(self) -> List[Tuple]:
        raise NotImplementedError()

    @abstractmethod
    def get_by_name(self, name: str) -> Optional[Tuple]:
        raise NotImplementedError()

    @abstractmethod
    def update(self, product_id: int, name: str, quantity: float, unit: str, cost_per_unit: float, sellable: int = 0) -> bool:
        raise NotImplementedError()

    @abstractmethod
    def delete(self, product_id: int) -> bool:
        raise NotImplementedError()

    @abstractmethod
    def update_stock(self, product_id: int, new_quantity: float):
        raise NotImplementedError()

    @abstractmethod
    def get_by_id(self, product_id: int) -> Optional[Tuple]:
        raise NotImplementedError()
