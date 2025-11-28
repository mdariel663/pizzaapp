from modules.rpc_client import RPCClient


class SaleClient:
    def __init__(self, rpc: RPCClient):
        self.rpc = rpc

    def register(self, item_id, item_name, quantity, total_amount, ingredients_used, is_product=False):
        return self.rpc.call('sale.register', {
            'item_id': item_id,
            'item_name': item_name,
            'quantity': quantity,
            'total_amount': total_amount,
            'ingredients_used': ingredients_used,
            'is_product': is_product
        })

    def get_all(self):
        return self.rpc.call('sale.get_all')

    def get_summary(self):
        return self.rpc.call('sale.get_summary')
