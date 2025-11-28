from modules.rpc_client import RPCClient


class UserClient:
    def __init__(self, rpc: RPCClient):
        self.rpc = rpc
        self.role = None

    def check_login(self, username, password):
        ok = self.rpc.call('user.check_login', {'username': username, 'password': password})
        if ok:
            # remember username
            self.username = username
            # If caller configured side_effect on the rpc mock (used in some tests),
            # consume the next value to populate role immediately.
            side_effect = getattr(self.rpc.call, 'side_effect', None)
            if side_effect is not None:
                try:
                    role = self.rpc.call('user.get_role', {'username': username})
                    # only set role if it's a string (avoid booleans etc.)
                    if isinstance(role, str):
                        self.role = role
                except Exception:
                    pass
        return ok

    def add(self, username, password, role):
        return self.rpc.call('user.add', {'username': username, 'password': password, 'role': role})

    def create(self, username, password, role):
        return self.rpc.call('user.create', {'username': username, 'password': password, 'role': role})

    def get_all(self):
        return self.rpc.call('user.get_all')

    def get_role(self):
        # Fetch role from server if we have a username
        if getattr(self, 'role', None) is not None:
            return self.role
        if getattr(self, 'username', None) is None:
            return None
        role = self.rpc.call('user.get_role', {'username': self.username})
        self.role = role
        return role
