from abc import ABC, abstractmethod
from typing import Any, Dict, Optional


class ITransport(ABC):
    @abstractmethod
    def call(self, method: str, params: Optional[Dict[str, Any]] = None) -> Any:
        pass


class ITransportHandler(ABC):
    @abstractmethod
    def register_handler(self, method: str, handler) -> None:
        pass

    @abstractmethod
    def handle(self, method: str, params: Optional[Dict[str, Any]] = None) -> Any:
        pass
