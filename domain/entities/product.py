from dataclasses import dataclass
from typing import Optional


@dataclass
class Product:
    id: Optional[int]
    name: str
    quantity: float
    unit: Optional[str]
    cost_per_unit: float
    sellable: int = 0
