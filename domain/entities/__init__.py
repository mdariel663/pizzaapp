"""Domain entities package."""

from .user import User
from .product import Product
from .unit import Unit
from .dish import Dish
from .sale import Sale

__all__ = ["User", "Product", "Unit", "Dish", "Sale"]
