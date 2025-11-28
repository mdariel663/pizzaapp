"""Server service interfaces package.

Provides abstract base classes for domain services used by the RPC
server implementation. This allows the server wiring to depend on
interfaces rather than concrete model implementations (Dependency
Inversion / SOLID).
"""
# Keep imports at top before any definitions
from abc import ABC, abstractmethod
from typing import Any

from .product_service import ProductService
from .unit_service import UnitService
from .dish_service import DishService
from .sale_service import SaleService
from .user_service import UserService


class ServerInterface(ABC):
    @abstractmethod
    def start(self) -> Any:
        """Start the server (non-blocking). Returns the thread or object managing the running server."""
        raise NotImplementedError()

    @abstractmethod
    def stop(self) -> None:
        """Stop the server gracefully."""
        raise NotImplementedError()

__all__ = [
    "ServerInterface",
    "ProductService",
    "UnitService",
    "DishService",
    "SaleService",
    "UserService",
]
