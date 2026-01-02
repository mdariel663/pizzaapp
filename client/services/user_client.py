from typing import Optional
from modules.rpc_client import RPCClient


class UserClient:
    def __init__(self, rpc: RPCClient):
        self.rpc = rpc
        self.role = None

    def check_login(self, username, password):
        ok = self.rpc.call(
            "user.check_login", {"username": username, "password": password}
        )
        if ok:
            self.username = username
            try:
                role = self.rpc.call("user.get_role", {"username": username})
                if isinstance(role, str):
                    self.role = role
            except Exception:
                self.role = None
        return ok

    def add(self, username, password, role):
        return self.rpc.call(
            "user.add", {"username": username, "password": password, "role": role}
        )

    def create(self, username, password, role):
        return self.rpc.call(
            "user.create", {"username": username, "password": password, "role": role}
        )

    def get_role(self, username: Optional[str] = None) -> Optional[str]:
        if username:
            return self.rpc.call("user.get_role", {"username": username})
        return self.role if hasattr(self, "role") else None
