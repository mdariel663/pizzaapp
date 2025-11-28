from modules.rpc_client import RPCClient


class SaleClient:
    def __init__(self, rpc: RPCClient):
        self.rpc = rpc

    def register(self, dish_id, name, quantity, total, ingredients_used, is_product=False):
        return self.rpc.call('sale.register', {'dish_id': dish_id, 'name': name, 'quantity': quantity, 'total': total, 'ingredients_used': ingredients_used, 'is_product': is_product})
