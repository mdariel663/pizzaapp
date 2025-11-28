from typing import List, Tuple

from domain.repositories.sale_repository import SaleRepository


class SaleService:
    def __init__(self, sale_repository: SaleRepository):
        self._repo = sale_repository

    def register(self, dish_id: int, name: str, quantity: int, total: float, ingredients_used: List[Tuple[int, float]], is_product: bool = False) -> bool:
        return self._repo.register(dish_id, name, quantity, total, ingredients_used, is_product)
