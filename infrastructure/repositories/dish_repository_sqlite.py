from typing import List, Optional, Tuple

from domain.repositories.dish_repository import DishRepository
from models.dish import Dish as RawDishModel


class SQLiteDishRepository(DishRepository):
    def __init__(self, db):
        self._raw = RawDishModel(db)

    def add_dish(self, name: str, sale_price: float) -> Optional[int]:
        return self._raw.add_dish(name, sale_price)

    def add_ingredient_to_dish(self, dish_id: int, product_id: int, quantity_needed: float) -> bool:
        return self._raw.add_ingredient_to_dish(dish_id, product_id, quantity_needed)

    def get_ingredients_for_dish(self, dish_id: int) -> List[Tuple]:
        return self._raw.get_ingredients_for_dish(dish_id)

    def get_all_dishes(self) -> List[Tuple]:
        return self._raw.get_all_dishes()

    def delete_from_id(self, dish_id: int):
        return self._raw.delete_from_id(dish_id)

    def update_dish(self, name: str, price: float, dish_id: int):
        return self._raw.update_dish(name, price, dish_id)

    def get_dish_by_name(self, name: str):
        return self._raw.get_dish_by_name(name)

    def get_dish_by_id(self, dish_id: int):
        return self._raw.get_dish_by_id(dish_id)
