from dataclasses import dataclass
from typing import Optional


@dataclass
class ServerConfig:
    host: str = "127.0.0.1"
    port: int = 6000
    db_path: Optional[str] = None


@dataclass
class ClientConfig:
    host: str = "127.0.0.1"
    port: int = 6000
    use_local: bool = False
