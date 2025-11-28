"""Server service interfaces package.

Provides abstract base classes for domain services used by the RPC
server implementation. This allows the server wiring to depend on
interfaces rather than concrete model implementations (Dependency
Inversion / SOLID).
"""
from .product_service import ProductService
from .unit_service import UnitService
from .dish_service import DishService
from .sale_service import SaleService
from .user_service import UserService

__all__ = [
    "ProductService",
    "UnitService",
    "DishService",
    "SaleService",
    "UserService",
]
