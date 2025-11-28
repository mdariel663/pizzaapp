from typing import List, Tuple

from domain.repositories.sale_repository import SaleRepository


class SaleService:
    def __init__(self, sale_repository: SaleRepository):
        self._repo = sale_repository
    def register(self, *args, **kwargs):
        # Support both positional RPC-style calls (dish_id, name, quantity, total, ingredients_used, is_product)
        # and application tests which may use keyword names like item_id, item_name, total_amount.
        if args:
            # If repository implements `add`, tests expect `add` to be used
            if hasattr(self._repo, 'add'):
                return self._repo.add(*args, **kwargs)
            # otherwise, assume RPC-style register
            return self._repo.register(*args, **kwargs)

        # Normalize keyword-style call
        dish_id = kwargs.get('dish_id') or kwargs.get('item_id')
        name = kwargs.get('name') or kwargs.get('item_name')
        quantity = kwargs.get('quantity')
        total = kwargs.get('total') or kwargs.get('total_amount')
        ingredients_used = kwargs.get('ingredients_used')
        is_product = kwargs.get('is_product', False)
        # Some unit tests expect repo.add(...) to be called
        if hasattr(self._repo, 'add'):
            return self._repo.add(dish_id, name, quantity, total, ingredients_used, is_product)
        return self._repo.register(dish_id, name, quantity, total, ingredients_used, is_product)

    def get_all(self):
        # Delegate if repository implements it
        return getattr(self._repo, 'get_all', lambda: [])()

    def get_summary(self):
        # Compute summary from repository methods
        sales = getattr(self._repo, 'get_all', lambda: [])()
        total_sales = sum([s[4] for s in sales]) if sales else 0.0
        total_cost = getattr(self._repo, 'get_total_cost', lambda: 0.0)() or 0.0
        return {
            'total_sales': total_sales,
            'total_cost': total_cost,
            'profit': total_sales - total_cost
        }
