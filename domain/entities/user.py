from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class User:
    id: Optional[int]
    username: str
    password: str
    role: str
