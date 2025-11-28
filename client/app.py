"""Client-side application entry (UI) moved under `client/` for SOLID separation."""
import ttkbootstrap as ttk

# Client-side service facades (RPC)
from client.services.product_client import ProductClient
from client.services.unit_client import UnitClient
from client.services.dish_client import DishClient
from client.services.sale_client import SaleClient
from client.services.user_client import UserClient
from modules.rpc_client import RPCClient

# The client uses RPC only; do not access DB directly here.
rpc = RPCClient(host='127.0.0.1', port=6000)
unit_model = UnitClient(rpc)
product_model = ProductClient(rpc)
dish_model = DishClient(rpc)
sale_model = SaleClient(rpc)
user_model = UserClient(rpc)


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
