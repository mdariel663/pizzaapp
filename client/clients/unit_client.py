from modules.rpc_client import RPCClient


class UnitClient:
    def __init__(self, rpc: RPCClient):
        self.rpc = rpc

    def get_active_unit_names(self):
        return self.rpc.call('unit.get_active_unit_names')

    def get_all(self):
        return self.rpc.call('unit.get_all')

    def add(self, name, active=1):
        return self.rpc.call('unit.add', {'name': name, 'active': active})

    def set_active(self, name, active=1):
        return self.rpc.call('unit.set_active', {'name': name, 'active': active})
