from abc import ABC, abstractmethod
from typing import List, Optional, Tuple

from domain.entities.dish import Dish


class DishRepository(ABC):
    @abstractmethod
    def add_dish(self, name: str, sale_price: float) -> Optional[int]:
        raise NotImplementedError()

    @abstractmethod
    def add_ingredient_to_dish(self, dish_id: int, product_id: int, quantity_needed: float) -> bool:
        raise NotImplementedError()

    @abstractmethod
    def get_ingredients_for_dish(self, dish_id: int) -> List[Tuple]:
        raise NotImplementedError()

    @abstractmethod
    def get_all_dishes(self) -> List[Tuple]:
        raise NotImplementedError()

    @abstractmethod
    def delete_from_id(self, dish_id: int):
        raise NotImplementedError()

    @abstractmethod
    def update_dish(self, name: str, price: float, dish_id: int):
        raise NotImplementedError()

    @abstractmethod
    def get_dish_by_name(self, name: str):
        raise NotImplementedError()

    @abstractmethod
    def get_dish_by_id(self, dish_id: int):
        raise NotImplementedError()
