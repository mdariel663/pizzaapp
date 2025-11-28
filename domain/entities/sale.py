from dataclasses import dataclass
from typing import Optional


@dataclass
class Sale:
    id: Optional[int]
    dish_id: Optional[int]
    product_id: Optional[int]
    dish_name: str
    quantity: int
    total: float
    created_at: Optional[str] = None
