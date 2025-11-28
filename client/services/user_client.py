from modules.rpc_client import RPCClient


class UserClient:
    def __init__(self, rpc: RPCClient):
        self.rpc = rpc
        self.role = None

    def check_login(self, username, password):
        ok = self.rpc.call('user.check_login', {'username': username, 'password': password})
        if ok:
            # obtain role to mimic previous User.role behavior
            try:
                role = self.rpc.call('user.get_role', {'username': username})
                self.role = role
            except Exception:
                self.role = None
        return ok

    def add(self, username, password, role):
        return self.rpc.call('user.add', {'username': username, 'password': password, 'role': role})

    def create(self, username, password, role):
        return self.rpc.call('user.create', {'username': username, 'password': password, 'role': role})

    def get_all(self):
        return self.rpc.call('user.get_all')

    def get_role(self):
        return self.role
