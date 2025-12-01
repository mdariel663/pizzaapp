from typing import List, Tuple

from domain.repositories.sale_repository import SaleRepository
from models.sale import Sale as RawSaleModel
from models.product import Product as RawProductModel
from modules.models.abs.database import DatabaseManager


class SQLiteSaleRepository(SaleRepository):
    def __init__(self, db: DatabaseManager, product_model=None):
        # models.sale expects a product_model to update stock; pass raw product model if provided
        if product_model is None:
            product_model = RawProductModel(db)
        self._raw = RawSaleModel(db, product_model)

    def register(self, dish_id: int, name: str, quantity: int, total: float, ingredients_used: List[Tuple[int, float]], is_product: bool = False) -> bool:
        return self._raw.register(dish_id, name, quantity, total, ingredients_used, is_product)

    def get_all(self) -> List[Tuple]:
        try:
            rows = self._raw.db.fetchall("SELECT id, dish_id, dish_name, quantity, total, created_at FROM sales ORDER BY id")
            return [tuple(r) for r in rows]
        except Exception:
            return []

    def get_total_cost(self) -> float:
        try:
            cur = self._raw.db
            # Sum costs for dish ingredients
            total_cost_dishes = cur.fetchone("SELECT SUM(p.cost_per_unit * di.quantity_needed * s.quantity) FROM sales s JOIN dish_ingredients di ON s.dish_id = di.dish_id JOIN products p ON di.product_id = p.id WHERE s.dish_id IS NOT NULL AND s.dish_id != 0")[0] or 0.0
            # Sum costs for direct product sales
            total_cost_products = cur.fetchone("SELECT SUM(p.cost_per_unit * s.quantity) FROM sales s JOIN products p ON s.product_id = p.id WHERE s.product_id IS NOT NULL")[0] or 0.0
            return float(total_cost_dishes + total_cost_products)
        except Exception:
            return 0.0
