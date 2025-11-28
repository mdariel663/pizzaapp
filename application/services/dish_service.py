from typing import List, Optional, Tuple

from domain.repositories.dish_repository import DishRepository


class DishService:
    def __init__(self, dish_repository: DishRepository):
        self._repo = dish_repository
    def add(self, name: str, sale_price: float) -> Optional[int]:
        return self._repo.add(name, sale_price)

    def add_ingredient_to_dish(self, dish_id: int, product_id: int, quantity_needed: float) -> bool:
        return self._repo.add_ingredient_to_dish(dish_id, product_id, quantity_needed)

    def get_ingredients_for_dish(self, dish_id: int) -> List[Tuple]:
        return self._repo.get_ingredients_for_dish(dish_id)

    def get_all(self) -> List[Tuple]:
        return self._repo.get_all()

    def delete(self, dish_id: int):
        return self._repo.delete(dish_id)

    def update(self, dish_id: int, name: str, price: float):
        return self._repo.update(dish_id, name, price)

    def get_by_name(self, name: str):
        return self._repo.get_by_name(name)

    def get_by_id(self, dish_id: int):
        return self._repo.get_by_id(dish_id)
