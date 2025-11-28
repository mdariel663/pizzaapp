"""Domain repository interfaces package."""

from .user_repository import UserRepository
from .product_repository import ProductRepository
from .unit_repository import UnitRepository
from .dish_repository import DishRepository
from .sale_repository import SaleRepository

__all__ = [
    "UserRepository",
    "ProductRepository",
    "UnitRepository",
    "DishRepository",
    "SaleRepository",
]
