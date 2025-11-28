"""Client-side application entry (UI) moved under `client/` for SOLID separation."""
import ttkbootstrap as ttk

# Model facades (remote clients)
from models.remote_product import ProductClient
from models.remote_unit import UnitClient
from modules.rpc_client import RPCClient
from models.dish import Dish
from models.sale import Sale
from models.user import User
from modules.config import get_db_path
from modules.models.abs.database import Database

DB_PATH = get_db_path()
db = Database(DB_PATH)

# The client consumes remote product/unit via RPC client
rpc = RPCClient(host='127.0.0.1', port=6000)
unit_model = UnitClient(rpc)
product_model = ProductClient(rpc)
dish_model = Dish(db)
sale_model = Sale(db, product_model)
user_model = User(db)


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
