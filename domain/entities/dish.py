from dataclasses import dataclass
from typing import Optional


@dataclass
class Dish:
    id: Optional[int]
    name: str
    sale_price: float
