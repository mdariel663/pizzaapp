from typing import List, Optional, Tuple

from domain.repositories.dish_repository import DishRepository


class DishService:
    def __init__(self, dish_repository: DishRepository):
        self._repo = dish_repository

    def add_dish(self, name: str, sale_price: float) -> Optional[int]:
        return self._repo.add_dish(name, sale_price)

    def add_ingredient_to_dish(self, dish_id: int, product_id: int, quantity_needed: float) -> bool:
        return self._repo.add_ingredient_to_dish(dish_id, product_id, quantity_needed)

    def get_ingredients_for_dish(self, dish_id: int) -> List[Tuple]:
        return self._repo.get_ingredients_for_dish(dish_id)

    def get_all_dishes(self) -> List[Tuple]:
        return self._repo.get_all_dishes()

    def delete_from_id(self, dish_id: int):
        return self._repo.delete_from_id(dish_id)

    def update_dish(self, name: str, price: float, dish_id: int):
        return self._repo.update_dish(name, price, dish_id)

    def get_dish_by_name(self, name: str):
        return self._repo.get_dish_by_name(name)

    def get_dish_by_id(self, dish_id: int):
        return self._repo.get_dish_by_id(dish_id)
