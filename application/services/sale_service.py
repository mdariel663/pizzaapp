from typing import List, Tuple

from domain.repositories.sale_repository import SaleRepository


class SaleService:
    def __init__(self, sale_repository: SaleRepository):
        self._repo = sale_repository
    def register(self, item_id: int, item_name: str, quantity: int, total_amount: float, ingredients_used: List[Tuple[int, float]], is_product: bool = False):
        return self._repo.add(item_id, item_name, quantity, total_amount, ingredients_used, is_product)

    def get_all(self):
        return self._repo.get_all()

    def get_summary(self):
        sales = self._repo.get_all()
        total_sales = sum([s[4] for s in sales]) if sales else 0.0
        total_cost = self._repo.get_total_cost()
        profit = total_sales - (total_cost if total_cost is not None else 0.0)
        return {
            'total_sales': total_sales,
            'total_cost': total_cost,
            'profit': profit
        }
