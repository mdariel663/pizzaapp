# main.py
import ttkbootstrap as ttk
import tkinter as _tk
from tkinter import messagebox as _tk_messagebox

# Provide a safe `ttk.dialogs.Messagebox` compatibility wrapper so existing
# `ttk.dialogs.Messagebox.*` calls keep working whether ttkbootstrap's
# dialogs are available or fallback to `tkinter.messagebox`.
try:
    from ttkbootstrap.dialogs import Messagebox as _TBMessagebox

    class _MessageboxWrapper:
        @staticmethod
        def show_error(msg, title="Error", parent=None):
            if hasattr(_TBMessagebox, 'show_error'):
                return _TBMessagebox.show_error(msg, title=title, parent=parent)
            return _tk_messagebox.showerror(title, msg, parent=parent)

        @staticmethod
        def show_info(msg, title="Info", parent=None):
            if hasattr(_TBMessagebox, 'show_info'):
                return _TBMessagebox.show_info(msg, title=title, parent=parent)
            return _tk_messagebox.showinfo(title, msg, parent=parent)

        @staticmethod
        def show_warning(msg, title="Advertencia", parent=None):
            if hasattr(_TBMessagebox, 'show_warning'):
                return _TBMessagebox.show_warning(msg, title=title, parent=parent)
            return _tk_messagebox.showwarning(title, msg, parent=parent)

        @staticmethod
        def show_error_details(msg, title="Error", parent=None):
            if hasattr(_TBMessagebox, 'show_error_details'):
                return _TBMessagebox.show_error_details(msg, title=title, parent=parent)
            return _tk_messagebox.showerror(title, msg, parent=parent)

        @staticmethod
        def okcancel(msg, title="Confirmar", parent=None):
            # ttkbootstrap returns string like 'OK'/'Cancel'; tkinter returns boolean.
            if hasattr(_TBMessagebox, 'okcancel'):
                return _TBMessagebox.okcancel(msg, title=title, parent=parent)
            result = _tk_messagebox.askokcancel(title, msg, parent=parent)
            return "OK" if result else "Cancel"

    ttk.dialogs = type('D', (), {})()
    ttk.dialogs.Messagebox = _MessageboxWrapper
except Exception:
    ttk.dialogs = type('D', (), {})()
    class _MessageboxWrapperFallback:
        @staticmethod
        def show_error(msg, title="Error", parent=None):
            return _tk_messagebox.showerror(title, msg, parent=parent)

        @staticmethod
        def show_info(msg, title="Info", parent=None):
            return _tk_messagebox.showinfo(title, msg, parent=parent)

        @staticmethod
        def show_warning(msg, title="Advertencia", parent=None):
            return _tk_messagebox.showwarning(title, msg, parent=parent)

        @staticmethod
        def okcancel(msg, title="Confirmar", parent=None):
            result = _tk_messagebox.askokcancel(title, msg, parent=parent)
            return "OK" if result else "Cancel"

    ttk.dialogs.Messagebox = _MessageboxWrapperFallback
from utils.logger import logger
from components.styles import apply_styles
from components.buttons import ModernButton, BackButton, DangerButton
from components.inputs import LabeledEntry
from components.cards import Card

# Modelos
from models.dish import Dish
from models.user import User
from models.sale import Sale
from models.product import Product
# Configuración DB
from modules.models.abs.database import Database
from modules.config import get_db_path
from views import login as view_login, admin as view_admin, employee as view_employee, products as view_products, dishes as view_dishes, sales as view_sales, reports as view_reports

DB_PATH = get_db_path()
db = Database(DB_PATH)

# Modelos con inyección de dependencias
user_model = User(db)
product_model = Product(db)
dish_model = Dish(db)
sale_model = Sale(db, product_model)


class PizzeriaApp:
    def __init__(self, root):
        self.root = root
        self.root.title("PizzApp - Gestión de Pizzería")
        self.root.geometry("700x500")
        self.root.resizable(True, True)

        apply_styles(self.root)

        # Guardar referencias a modelos
        self.user_model = user_model
        self.product_model = product_model
        self.dish_model = dish_model
        self.sale_model = sale_model
        self.db = db

        self.login_window()
        logger.info("Aplicación iniciada")

    def clear_window(self):
        for widget in self.root.winfo_children():
            widget.destroy()
        logger.info("Ventana limpiada")

    # -------------------- LOGIN --------------------
    def login_window(self):
        # Delegate to views.login
        view_login.show_login(self)

    def check_login(self):
        username = self.username_input.get()
        password = self.password_input.get()

        if not username or not password:
            ttk.dialogs.Messagebox.show_error("Usuario y contraseña requeridos", "Error")
            return

        if self.user_model.check_login(username, password):
            logger.info("Usuario '%s' logueado correctamente como '%s'", 
                        username, self.user_model.role)
            
            if self.user_model.role == "admin":
                self.admin_window()
            else:
                self.employee_window()
        else:
            logger.warning(f"Intento de login fallido para usuario: {username}")
            ttk.dialogs.Messagebox.show_error("Credenciales incorrectas", "Error")

    def admin_window(self):
        view_admin.show_admin(self)
    
    def employee_window(self):
        view_employee.show_employee(self)
    
    def create_dish_context_menu(self):
        # Delegate to dishes view
        view_dishes.create_dish_context_menu(self)
    
    def show_dish_context_menu(self, event):
        view_dishes.show_dish_context_menu(self, event)

    def get_selected_dish(self):
        return view_dishes.get_selected_dish(self)
    
    def edit_selected_dish(self):
        view_dishes.edit_selected_dish(self)
    def delete_selected_dish(self):
        view_dishes.delete_selected_dish(self)

    def view_dish_ingredients(self):
        view_dishes.view_dish_ingredients(self)
    def products_and_dishes_window(self):
        view_products.show_products_and_dishes(self)

    def load_products(self):
        return view_products._load_products(self)

    def add_product_window(self):
        return view_products._add_product_window(self)

    # -------------------- PLATOS --------------------
    def dishes_window(self):
        # Use products view which contains both tabs, including dishes
        return view_products.show_products_and_dishes(self)

    def load_dishes(self):
        return view_dishes.load_dishes(self)

    def add_dish_window(self):
        return view_dishes.add_dish_window(self)

    def open_ingredients_window(self, dish_id, dish_name):
        return view_dishes.open_ingredients_window(self, dish_id, dish_name)

    # -------------------- VENTAS --------------------
    def sales_window(self):
        return view_sales.show_sales(self)

    def _get_index_in_list(self, text, lst):
        # Helper: find index by matching the start of the string (used for combobox entries)
        try:
            for i, v in enumerate(lst):
                if v == text:
                    return i
            return -1
        except Exception:
            return -1

    # -------------------- REPORTES --------------------
    def report_window(self):
        return view_reports.show_reports(self)


# ===================== RUN APP =====================
if __name__ == "__main__":
    # Create main window without passing the theme here; the theme is set inside apply_styles()
    root = ttk.Window()
    app = PizzeriaApp(root)
    root.mainloop()
