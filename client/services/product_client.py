from modules.rpc_client import RPCClient


class ProductClient:
    def __init__(self, rpc: RPCClient):
        self.rpc = rpc

    def add(self, name, quantity, unit, cost_per_unit, sellable=0):
        return self.rpc.call(
            "product.add",
            {
                "name": name,
                "quantity": quantity,
                "unit": unit,
                "cost_per_unit": cost_per_unit,
                "sellable": sellable,
            },
        )

    def get_all(self):
        return self.rpc.call("product.get_all")

    def get_by_name(self, name):
        return self.rpc.call("product.get_by_name", {"name": name})

    def update_product(
        self, product_id, name, quantity, unit, cost_per_unit, sellable=0
    ):
        return self.rpc.call(
            "product.update",
            {
                "id": product_id,
                "name": name,
                "quantity": quantity,
                "unit": unit,
                "cost_per_unit": cost_per_unit,
                "sellable": sellable,
            },
        )

    def delete_from_id(self, product_id):
        return self.rpc.call("product.delete", {"product_id": product_id})

    def update_stock(self, product_id, new_quantity):
        return self.rpc.call(
            "product.update_stock", {"id": product_id, "new_quantity": new_quantity}
        )

    def get_by_id(self, product_id):
        return self.rpc.call("product.get_by_id", {"id": product_id})
