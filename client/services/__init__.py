"""Client service facades (RPC or transport-backed)"""

from .product_client import ProductClient
from .unit_client import UnitClient
from .dish_client import DishClient
from .sale_client import SaleClient
from .user_client import UserClient

__all__ = ["ProductClient", "UnitClient", "DishClient", "SaleClient", "UserClient"]
