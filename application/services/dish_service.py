from typing import List, Optional, Tuple

from domain.repositories.dish_repository import DishRepository


class DishService:
    def __init__(self, dish_repository: DishRepository):
        self._repo = dish_repository
    # Provide both application-level friendly API and repository RPC-compatible API
    def add(self, name: str, sale_price: float) -> Optional[int]:
        # Prefer repository-style `add` used by unit tests, fallback to `add_dish`
        if hasattr(self._repo, 'add'):
            return self._repo.add(name, sale_price)
        return getattr(self._repo, 'add_dish')(name, sale_price)

    def add_dish(self, name: str, sale_price: float) -> Optional[int]:
        return getattr(self._repo, 'add_dish')(name, sale_price)

    def add_ingredient_to_dish(self, dish_id: int, product_id: int, quantity_needed: float) -> bool:
        return getattr(self._repo, 'add_ingredient_to_dish')(dish_id, product_id, quantity_needed)

    def get_ingredients_for_dish(self, dish_id: int) -> List[Tuple]:
        return getattr(self._repo, 'get_ingredients_for_dish')(dish_id)

    def get_all(self) -> List[Tuple]:
        # Prefer `get_all` on repo (used by unit tests), fallback to `get_all_dishes`
        if hasattr(self._repo, 'get_all'):
            return self._repo.get_all()
        return getattr(self._repo, 'get_all_dishes')()

    def get_all_dishes(self) -> List[Tuple]:
        return getattr(self._repo, 'get_all_dishes')()

    def delete(self, dish_id: int):
        # Some repo mocks use `delete`, others `delete_from_id`
        if hasattr(self._repo, 'delete'):
            return self._repo.delete(dish_id)
        return getattr(self._repo, 'delete_from_id', lambda _id: False)(dish_id)

    def delete_from_id(self, dish_id: int):
        return getattr(self._repo, 'delete_from_id', lambda _id: False)(dish_id)

    def update(self, dish_id: int, name: str, price: float):
        # Unit tests expect repo.update(product_id, name, price)
        if hasattr(self._repo, 'update'):
            return self._repo.update(dish_id, name, price)
        return getattr(self._repo, 'update_dish', lambda _n, _p, _id: False)(name, price, dish_id)

    def update_dish(self, name: str, price: float, dish_id: int):
        return getattr(self._repo, 'update_dish', lambda _n, _p, _id: False)(name, price, dish_id)

    def get_by_name(self, name: str):
        if hasattr(self._repo, 'get_by_name'):
            return self._repo.get_by_name(name)
        return getattr(self._repo, 'get_dish_by_name', lambda _n: None)(name)

    def get_dish_by_name(self, name: str):
        return getattr(self._repo, 'get_dish_by_name', lambda _n: None)(name)

    def get_by_id(self, dish_id: int):
        if hasattr(self._repo, 'get_by_id'):
            return self._repo.get_by_id(dish_id)
        return getattr(self._repo, 'get_dish_by_id', lambda _id: None)(dish_id)

    def get_dish_by_id(self, dish_id: int):
        return getattr(self._repo, 'get_dish_by_id', lambda _id: None)(dish_id)
