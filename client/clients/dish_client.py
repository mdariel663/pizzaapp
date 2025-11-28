from modules.rpc_client import RPCClient


class DishClient:
    def __init__(self, rpc: RPCClient):
        self.rpc = rpc

    def get_all_dishes(self):
        return self.rpc.call('dish.get_all_dishes')

    def add_dish(self, name, price):
        return self.rpc.call('dish.add_dish', {'name': name, 'price': price})

    def add_ingredient_to_dish(self, dish_id, product_id, quantity_needed):
        return self.rpc.call('dish.add_ingredient_to_dish', {'dish_id': dish_id, 'product_id': product_id, 'quantity_needed': quantity_needed})

    def get_ingredients_for_dish(self, dish_id):
        return self.rpc.call('dish.get_ingredients_for_dish', {'dish_id': dish_id})

    def delete_from_id(self, dish_id):
        return self.rpc.call('dish.delete_from_id', {'dish_id': dish_id})

    def update_dish(self, name, price, dish_id):
        return self.rpc.call('dish.update', {'name': name, 'price': price, 'dish_id': dish_id})

    def get_dish_by_name(self, name):
        return self.rpc.call('dish.get_by_name', {'name': name})
