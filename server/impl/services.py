from typing import List, Optional, Tuple
from domain.repositories.user_repository import UserRepository
from modules.models.abs.database import DatabaseManager
from server.interfaces.product_service import ProductService
from server.interfaces.unit_service import UnitService
from server.interfaces.dish_service import DishService
from server.interfaces.sale_service import SaleService
from server.interfaces.user_service import UserService
from models.product import Product
from infrastructure.repositories.product_repository_sqlite import SQLiteProductRepository
from application.services.product_service import ProductService as AppProductService
from infrastructure.repositories.user_repository_sqlite import SQLiteUserRepository
from application.services.user_service import UserService as AppUserService
from infrastructure.repositories.unit_repository_sqlite import SQLiteUnitRepository
from application.services.unit_service import UnitService as AppUnitService
from infrastructure.repositories.dish_repository_sqlite import SQLiteDishRepository
from application.services.dish_service import DishService as AppDishService
from infrastructure.repositories.sale_repository_sqlite import SQLiteSaleRepository
from application.services.sale_service import SaleService as AppSaleService


class ProductServiceImpl(ProductService):
    def __init__(self, db: DatabaseManager):
        repo = SQLiteProductRepository(db)
        self._service = AppProductService(repo)
        # Expose the underlying raw product model so other services (eg. Sale)
        # can reuse the same model instance instead of creating another
        # connection-backed model which may cause locking/contention.
        try:
            self._model = getattr(repo, "_raw", None)
        except Exception:
            self._model = None

    def add(self, name: str, quantity: float, unit: str, cost_per_unit: float, sellable: int = 0) -> Optional[int]:
        return self._service.add(name, quantity, unit, cost_per_unit, sellable)

    def get_all(self) -> List[Tuple]:
        return self._service.get_all()

    def get_by_name(self, name: str) -> Optional[Tuple]:
        return self._service.get_by_name(name)

    def update(self, product_id: int, name: str, quantity: float, unit: str, cost_per_unit: float, sellable: int = 0) -> bool:
        return self._service.update(product_id, name, quantity, unit, cost_per_unit, sellable)

    def delete(self, product_id: int) -> bool:
        return self._service.delete(product_id)

    def update_stock(self, product_id: int, new_quantity: float):
        return self._service.update_stock(product_id, new_quantity)

    def get_by_id(self, product_id: int) -> Optional[Tuple]:
        return self._service.get_by_id(product_id)


class UnitServiceImpl(UnitService):
    def __init__(self, db: DatabaseManager):
        repo = SQLiteUnitRepository(db)
        self._service = AppUnitService(repo)

    def get_active_unit_names(self) -> List[str]:
        return self._service.get_active_unit_names()

    def get_all(self) -> List[Tuple]:
        return self._service.get_all()

    def add(self, name: str, active: int = 1) -> Optional[int]:
        return self._service.add(name, active)

    def set_active(self, name: str, active: int = 1) -> bool:
        return self._service.set_active(name, active)


class DishServiceImpl(DishService):
    def __init__(self, db: DatabaseManager):
        repo = SQLiteDishRepository(db)
        self._service = AppDishService(repo)

    def add_dish(self, name: str, sale_price: float) -> Optional[int]:
        return self._service.add_dish(name, sale_price)

    def add_ingredient_to_dish(self, dish_id: int, product_id: int, quantity_needed: float) -> bool:
        return self._service.add_ingredient_to_dish(dish_id, product_id, quantity_needed)

    def get_ingredients_for_dish(self, dish_id: int) -> List[Tuple]:
        return self._service.get_ingredients_for_dish(dish_id)

    def get_all_dishes(self) -> List[Tuple]:
        return self._service.get_all_dishes()

    def delete_from_id(self, dish_id: int):
        return self._service.delete_from_id(dish_id)
    
    def update_dish(self, name: str, price: float, dish_id: int):
        return self._service.update_dish(name, price, dish_id)

    def get_dish_by_name(self, name: str):
        return self._service.get_dish_by_name(name)


class SaleServiceImpl(SaleService):
    def __init__(self, db: DatabaseManager, product_model: Product):
        # Use repository which wraps the raw Sale model (it handles stock updates via product_model)
        repo = SQLiteSaleRepository(db, product_model)
        self._service = AppSaleService(repo)

    def register(self, dish_id: int, name: str, quantity: int, total: float, ingredients_used: List[Tuple[int, float]], is_product: bool = False) -> bool:
        return self._service.register(dish_id, name, quantity, total, ingredients_used, is_product)

    # Expose get_all and get_summary for RPC server handlers
    def get_all(self):
        return getattr(self._service, 'get_all', lambda: [])()

    def get_summary(self):
        return getattr(self._service, 'get_summary', lambda: {'total_sales': 0.0, 'total_cost': 0.0, 'profit': 0.0})()


class UserServiceImpl(UserService):
    def __init__(self, repo: UserRepository):
        # Use infrastructure repository + application service to follow DDD
        self._repo = repo
        self._service = AppUserService(repo)

    def check_login(self, username: str, password: str) -> bool:
        # Delegate to application service for authentication logic
        ok = self._service.check_login(username, password)
        # For compatibility with older code/tests that inspect the raw model's
        # `role` attribute via `user.get_role()` without username, ensure the
        # underlying raw model role is populated as well by calling the raw
        # model's check_login (it sets internal state).
        try:
            if ok and getattr(self._repo, '_raw', None) is not None:
                # raw.check_login returns True/False and sets raw.role
                self._repo._raw.check_login(username, password)
        except Exception:
            pass
        return ok

    def create(self, username: str, password: str, role: str) -> Optional[int]:
        return self._service.create(username, password, role)

    def get_role(self, username: str = None) -> Optional[str]:
        # If a username was provided, delegate to application service / repo
        if username:
            try:
                return self._service.get_role(username)
            except Exception as e:
                print("ExceptionGetRole" , e)
                return None
        # Otherwise, try to read the last role set on the raw user model (compat)
        try:
            raw = getattr(self._repo, '_raw', None)
            return getattr(raw, 'role', None)
        except Exception:
            return None
