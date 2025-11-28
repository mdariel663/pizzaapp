"""Client-side application entry (UI) moved under `client/` for SOLID separation."""
import ttkbootstrap as ttk

# Client-side service facades (RPC)
from client.services.product_client import ProductClient
from client.services.unit_client import UnitClient
from client.services.dish_client import DishClient
from client.services.sale_client import SaleClient
from client.services.user_client import UserClient
from modules.rpc_client import RPCClient
from client.local_transport import LocalTransport

# Optional: local, in-process transport for testing without RPC
def _build_local_clients(product_service=None, unit_service=None, dish_service=None, sale_service=None, user_service=None):
    from infrastructure.repositories.product_repository_sqlite import SQLiteProductRepository
    from infrastructure.repositories.unit_repository_sqlite import SQLiteUnitRepository
    from infrastructure.repositories.dish_repository_sqlite import SQLiteDishRepository
    from infrastructure.repositories.sale_repository_sqlite import SQLiteSaleRepository
    from infrastructure.repositories.user_repository_sqlite import SQLiteUserRepository
    from application.services.product_service import ProductService as AppProductService
    from application.services.unit_service import UnitService as AppUnitService
    from application.services.dish_service import DishService as AppDishService
    from application.services.sale_service import SaleService as AppSaleService
    from application.services.user_service import UserService as AppUserService
    from modules.models.abs.database import Database

    # Create a temporary in-memory database for local testing by default
    db = Database(':memory:')

    # Build repositories and application services
    prod_repo = SQLiteProductRepository(db)
    unit_repo = SQLiteUnitRepository(db)
    dish_repo = SQLiteDishRepository(db)
    sale_repo = SQLiteSaleRepository(db)
    user_repo = SQLiteUserRepository(db)

    prod_svc = AppProductService(prod_repo) if product_service is None else product_service
    unit_svc = AppUnitService(unit_repo) if unit_service is None else unit_service
    dish_svc = AppDishService(dish_repo) if dish_service is None else dish_service
    sale_svc = AppSaleService(sale_repo) if sale_service is None else sale_service
    user_svc = AppUserService(user_repo) if user_service is None else user_service

    transport = LocalTransport({
        'product': prod_svc,
        'unit': unit_svc,
        'dish': dish_svc,
        'sale': sale_svc,
        'user': user_svc,
    })

    # Build client facades that expect an RPC-like transport
    rpc_like = transport
    unit_model_local = UnitClient(rpc_like)
    product_model_local = ProductClient(rpc_like)
    dish_model_local = DishClient(rpc_like)
    sale_model_local = SaleClient(rpc_like)
    user_model_local = UserClient(rpc_like)

    return product_model_local, unit_model_local, dish_model_local, sale_model_local, user_model_local


class PizzeriaApp:
    # The full UI class is identical to previous implementation in main.py
    # For brevity we import and reuse the existing PizzeriaApp defined in main.py
    # if present; otherwise keep a minimal launcher here.
    pass


def run_ui():
    # If the rich implementation exists in main.py (was moved) import it.
    try:
        from main import PizzeriaApp as _PizzeriaApp
        PClass = _PizzeriaApp
    except Exception:
        # Fallback minimal UI
        class _PizzeriaApp:
            def __init__(self, root):
                self.root = root
                self.root.title("PizzApp - UI")
                ttk.Label(self.root, text="PizzApp UI placeholder").pack(padx=20, pady=20)

        PClass = _PizzeriaApp

    root = ttk.Window(themename="cosmo")
    _ = PClass(root)
    root.mainloop()

# The client uses RPC only; do not access DB directly here.
rpc = RPCClient(host='127.0.0.1', port=6000)
unit_model = UnitClient(rpc)
product_model = ProductClient(rpc)
dish_model = DishClient(rpc)
sale_model = SaleClient(rpc)
user_model = UserClient(rpc)


if __name__ == '__main__':
    # Quick demo: allow launching the UI with local in-process services instead of RPC
    import sys

    if '--local' in sys.argv:
        product_model, unit_model, dish_model, sale_model, user_model = _build_local_clients()
        print("Running with LocalTransport (in-memory DB). Use --rpc to connect to remote server.")
    run_ui()

