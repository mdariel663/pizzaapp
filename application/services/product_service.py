from typing import List, Optional, Tuple

from domain.repositories.product_repository import ProductRepository


class ProductService:
    def __init__(self, product_repository: ProductRepository):
        self._repo = product_repository

    def add(self, name: str, quantity: float, unit: str, cost_per_unit: float, sellable: int = 0) -> Optional[int]:
        return self._repo.add(name, quantity, unit, cost_per_unit, sellable)

    def get_all(self) -> List[Tuple]:
        return self._repo.get_all()

    def get_by_name(self, name: str) -> Optional[Tuple]:
        return self._repo.get_by_name(name)

    def update(self, product_id: int, name: str, quantity: float, unit: str, cost_per_unit: float, sellable: int = 0) -> bool:
        return self._repo.update(product_id, name, quantity, unit, cost_per_unit, sellable)

    def delete(self, product_id: int) -> bool:
        return self._repo.delete(product_id)

    def update_stock(self, product_id: int, new_quantity: float):
        return self._repo.update_stock(product_id, new_quantity)

    def get_by_id(self, product_id: int) -> Optional[Tuple]:
        return self._repo.get_by_id(product_id)
