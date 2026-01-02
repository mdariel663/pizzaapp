from typing import List, Optional, Tuple
from modules.rpc_client import RPCClient
from client.services.product_client import ProductClient
from client.services.unit_client import UnitClient
from client.services.dish_client import DishClient
from client.services.sale_client import SaleClient
from client.services.user_client import UserClient


class ServiceFacade:
    def __init__(self, transport: RPCClient):
        self.user_client = UserClient(transport)
        self.unit_client = UnitClient(transport)
        self.product_client = ProductClient(transport)
        self.dish_client = DishClient(transport)
        self.sale_client = SaleClient(transport)

    def login(self, username: str, password: str) -> bool:
        return self.user_client.check_login(username, password)

    @property
    def current_role(self) -> Optional[str]:
        return getattr(self.user_client, "role", None)

    def get_products(self) -> List[Tuple]:
        return self.product_client.get_all()

    def get_product_by_name(self, name: str) -> Optional[Tuple]:
        return self.product_client.get_by_name(name)

    def add_product(
        self,
        name: str,
        quantity: float,
        unit: str,
        cost_per_unit: float,
        sellable: int = 0,
    ) -> Optional[int]:
        return self.product_client.add(name, quantity, unit, cost_per_unit, sellable)

    def update_product(
        self,
        product_id: int,
        name: str,
        quantity: float,
        unit: str,
        cost_per_unit: float,
        sellable: int = 0,
    ) -> bool:
        return self.product_client.update_product(
            product_id, name, quantity, unit, cost_per_unit, sellable
        )

    def delete_product(self, product_id: int) -> bool:
        return self.product_client.delete_from_id(product_id)

    def get_units(self) -> List[str]:
        return self.unit_client.get_active_unit_names()

    def get_dishes(self) -> List[Tuple]:
        return self.dish_client.get_all_dishes()

    def get_dish_by_name(self, name: str) -> Optional[Tuple]:
        return self.dish_client.get_dish_by_name(name)

    def add_dish(self, name: str, price: float) -> Optional[int]:
        return self.dish_client.add_dish(name, price)

    def update_dish(self, name: str, price: float, dish_id: int) -> bool:
        return self.dish_client.update_dish(name, price, dish_id)

    def delete_dish(self, dish_id: int) -> bool:
        return self.dish_client.delete_from_id(dish_id)

    def get_dish_ingredients(self, dish_id: int) -> List[Tuple]:
        return self.dish_client.get_ingredients_for_dish(dish_id)

    def add_ingredient_to_dish(
        self, dish_id: int, product_id: int, quantity_needed: float
    ) -> bool:
        return self.dish_client.add_ingredient_to_dish(
            dish_id, product_id, quantity_needed
        )

    def register_sale(
        self,
        dish_id: int,
        name: str,
        quantity: int,
        total: float,
        ingredients_used: List[Tuple[int, float]],
        is_product: bool = False,
    ) -> bool:
        return self.sale_client.register(
            dish_id, name, quantity, total, ingredients_used, is_product
        )

    def get_report_summary(self) -> dict:
        from modules.rpc_client import RPCClient

        if isinstance(self.sale_client, RPCClient):
            return self.sale_client.call("report.summary")
        return {"total_sales": 0.0, "total_cost": 0.0, "profit": 0.0}
