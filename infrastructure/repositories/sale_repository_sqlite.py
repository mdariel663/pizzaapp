from typing import List, Tuple

from domain.repositories.sale_repository import SaleRepository
from models.sale import Sale as RawSaleModel
from models.product import Product as RawProductModel


class SQLiteSaleRepository(SaleRepository):
    def __init__(self, db, product_model=None):
        # models.sale expects a product_model to update stock; pass raw product model if provided
        if product_model is None:
            product_model = RawProductModel(db)
        self._raw = RawSaleModel(db, product_model)

    def register(self, dish_id: int, name: str, quantity: int, total: float, ingredients_used: List[Tuple[int, float]], is_product: bool = False) -> bool:
        return self._raw.register(dish_id, name, quantity, total, ingredients_used, is_product)
