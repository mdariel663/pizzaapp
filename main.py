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
import argparse
from utils.logger import logger
from components.styles import apply_styles
from components.buttons import ModernButton, BackButton, DangerButton
from components.inputs import LabeledEntry
from components.cards import Card

# Modelos
from models.dish import Dish
from models.user import User
from models.sale import Sale
from models.remote_product import ProductClient
from models.remote_unit import UnitClient
from modules.rpc_server import RPCServer
from modules.rpc_client import RPCClient
# Configuración DB
from modules.models.abs.database import Database
from modules.config import get_db_path

DB_PATH = get_db_path()
db = Database(DB_PATH)

# Parse CLI args: allow running in RPC-only mode with custom port
parser = argparse.ArgumentParser(add_help=False)
parser.add_argument('-p', '--port', type=int, help='Start RPC server only on given port (no UI)')
args, _ = parser.parse_known_args()

# Modelos con inyección de dependencias
user_model = User(db)

if args.port:
    # RPC-only mode: start server and exit (no UI)
    rpc_server = RPCServer(DB_PATH, host='127.0.0.1', port=args.port)
    rpc_server.start()
    logger.info(f"RPC-only mode: server started on port {args.port}. Exiting main UI launcher.")
    # Keep process alive until keyboard interrupt
    try:
        while True:
            import time
            time.sleep(1)
    except KeyboardInterrupt:
        rpc_server.stop()
        logger.info("RPC server stopped via KeyboardInterrupt")
    raise SystemExit(0)

# Start in-process RPC server to host the application logic and models
rpc_server = RPCServer(DB_PATH, host='127.0.0.1', port=6000)
rpc_server.start()

# RPC client and remote model facades (adhere to original model API)
rpc = RPCClient(host='127.0.0.1', port=6000)
unit_model = UnitClient(rpc)
product_model = ProductClient(rpc)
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
        self.unit_model = unit_model
        self.dish_model = dish_model
        self.sale_model = sale_model

        self.login_window()
        logger.info("Aplicación iniciada")

    def clear_window(self):
        for widget in self.root.winfo_children():
            widget.destroy()
        logger.info("Ventana limpiada")

    # -------------------- LOGIN --------------------
    def login_window(self):
        self.clear_window()
        card = Card(self.root, "🔐 Iniciar Sesión")

        self.username_input = LabeledEntry(card, "Usuario")
        self.password_input = LabeledEntry(card, "Contraseña", show="*")

        ModernButton(card, "Ingresar", self.check_login, style="success")
        self.username_input.focus()

    def _release_modal_toplevels(self):
        """Release any modal grabs and destroy leftover Toplevel windows.

        Some modal dialogs or transient toplevels may remain with a grab
        set, leaving the main window unresponsive (white/blocked). Call
        this before switching to main views to ensure no modal blocks
        user interaction.
        """
        try:
            # Release any global grab on the root (if set)
            logger.info("Releasing any global grab on root (if present)")
            self.root.grab_release()
        except Exception:
            logger.debug("No global grab to release or release failed")
            pass

        # Destroy any existing Toplevel children to avoid invisible modals
        try:
            for w in list(self.root.winfo_children()):
                try:
                    # tkinter Toplevel is a separate window class
                    if isinstance(w, _tk.Toplevel):
                        logger.info(f"Destroying leftover Toplevel: {w}")
                        w.destroy()
                except Exception:
                    # ignore widgets that are not Toplevels
                    pass
        except Exception:
            pass

    def check_login(self):
        username = self.username_input.get()
        password = self.password_input.get()

        if not username or not password:
            ttk.dialogs.Messagebox.show_error("Usuario y contraseña requeridos", "Error")
            return

        if self.user_model.check_login(username, password):
            logger.info("Usuario '%s' logueado correctamente como '%s'", 
                        username, self.user_model.role)
            # Navegar a la vista correspondiente usando after para evitar
            # condiciones de redibujado que pueden dejar la ventana en blanco.
            if self.user_model.role == "admin":
                logger.info("Scheduling admin_window after login")
                # Ensure no leftover modal grabs/toplevels block the new view
                self._release_modal_toplevels()
                self.root.after(50, self.admin_window)
            else:
                logger.info("Scheduling employee_window after login")
                self._release_modal_toplevels()
                self.root.after(50, self.employee_window)
        else:
            logger.warning(f"Intento de login fallido para usuario: {username}")
            ttk.dialogs.Messagebox.show_error("Credenciales incorrectas", "Error")

    def admin_window(self):
        logger.info("Entering admin_window")
        # Ensure no lingering modal windows/grabs remain before switching views
        try:
            self._release_modal_toplevels()
            self.clear_window()
            card = Card(self.root, "👑 Panel de Administrador")

            logger.info("Admin window: card creado")

            # Crear botones con manejo de errores para evitar que un fallo deje
            # la ventana en blanco. Si la clase moderna falla, usar ttk.Button.
            try:
                ModernButton(card, "📦 Productos", self.products_and_dishes_window)
                logger.info("Admin window: boton Productos creado")
            except Exception as e:
                logger.error(f"Error creando boton Productos: {e}")
                btn = ttk.Button(card, text="📦 Productos", command=self.products_and_dishes_window)
                btn.pack(pady=5, padx=10, fill="x")

            try:
                ModernButton(card, "📈 Reportes de Ganancias", self.report_window)
                logger.info("Admin window: boton Reportes creado")
            except Exception as e:
                logger.error(f"Error creando boton Reportes: {e}")
                btn = ttk.Button(card, text="📈 Reportes de Ganancias", command=self.report_window)
                btn.pack(pady=5, padx=10, fill="x")

            try:
                # Temporarily use a plain ttk.Button here to avoid potential
                # issues inside the DangerButton wrapper that may kill the
                # process on some platforms/environments.
                logger.info("Creando boton Cerrar Sesion usando ttk.Button (temporal)")
                btn = ttk.Button(card, text="🚪 Cerrar sesión", command=self.login_window)
                btn.pack(pady=5, padx=10, fill="x")
                logger.info("Admin window: boton Cerrar Sesion creado (ttk.Button)")
            except Exception as e:
                logger.error(f"Error creando boton Cerrar sesion: {e}")

            # Forzar redraw inmediatamente
            try:
                self.root.update_idletasks()
                self.root.update()
            except Exception:
                pass
        except Exception as e:
            # Si algo falla al crear la interfaz, mostrar un fallback simple
            logger.error(f"Error inicializando admin_window: {e}")
            try:
                self.clear_window()
                fallback = Card(self.root, "⚠️ Error cargando Interfaz")
                ttk.Label(fallback, text="Ocurrió un error al mostrar el panel. Revisa los logs.").pack(pady=10)
                ttk.Button(fallback, text="Volver al Login", command=self.login_window).pack(pady=8)
                self.root.update()
            except Exception:
                # Si incluso el fallback falla, al menos loguearlo
                logger.error("Fallo al mostrar fallback en admin_window")
    
    def employee_window(self):
        try:
            self._release_modal_toplevels()
            self.clear_window()
            card = Card(self.root, "🧑‍🍳 Panel de Empleado")

            ModernButton(card, "💰 Registrar Venta", self.sales_window)
            DangerButton(card, "🚪 Cerrar sesión", self.login_window)
        except Exception as e:
            logger.error(f"Error inicializando employee_window: {e}")
            try:
                self.clear_window()
                fallback = Card(self.root, "⚠️ Error cargando Interfaz de Empleado")
                ttk.Label(fallback, text="Ocurrió un error al mostrar el panel. Revisa los logs.").pack(pady=10)
                ttk.Button(fallback, text="Volver al Login", command=self.login_window).pack(pady=8)
                self.root.update()
            except Exception:
                logger.error("Fallo al mostrar fallback en employee_window")
    
    def create_dish_context_menu(self):
        """Crea el menú contextual para la tabla de platos"""
        self.dish_context_menu = ttk.Menu(self.root, tearoff=0)
        self.dish_context_menu.add_command(label="✏️ Editar", command=self.edit_selected_dish)
        self.dish_context_menu.add_command(label="👁️ Ver ingredientes", command=self.view_dish_ingredients)
        self.dish_context_menu.add_separator()
        self.dish_context_menu.add_command(label="🗑️ Eliminar", 
                                           command=self.delete_selected_dish, foreground="red")

    def create_product_context_menu(self):
        """Crea el menú contextual para la tabla de insumos (productos)"""
        self.product_context_menu = ttk.Menu(self.root, tearoff=0)
        self.product_context_menu.add_command(label="✏️ Editar", command=self.edit_selected_product)
        self.product_context_menu.add_command(label="👁️ Ver detalles", command=self.view_product_details)
        self.product_context_menu.add_separator()
        self.product_context_menu.add_command(label="🗑️ Eliminar", command=self.delete_selected_product, foreground="red")
    
    def show_dish_context_menu(self, event):
        """Muestra el menú contextual si hay un ítem seleccionado"""
        # Identificar en qué ítem se hizo clic
        item = self.tree_dishes.identify_row(event.y)
        if item:
            self.tree_dishes.selection_set(item)
            self.dish_context_menu.post(event.x_root, event.y_root)
        else:
            # Si no hay selección, no mostrar menú
            pass

    def show_product_context_menu(self, event):
        """Muestra el menú contextual para insumos si hay un ítem seleccionado"""
        item = self.tree_products.identify_row(event.y)
        if item:
            self.tree_products.selection_set(item)
            self.product_context_menu.post(event.x_root, event.y_root)
        else:
            pass

    def get_selected_dish(self):
        """Helper: devuelve (dish_id, name, price) del plato seleccionado o None"""
        selection = self.tree_dishes.selection()
        if not selection:
            ttk.dialogs.Messagebox.show_warning("Selecciona un plato", "Advertencia")
            return None

        item = selection[0]
        values = self.tree_dishes.item(item, "values")
        # Buscar el ID real en la base de datos (por nombre)
        name = values[0]
        dish = self.dish_model.get_dish_by_name(name)
        if dish:
            return dish  # (id, name, sale_price)
        else:
            ttk.dialogs.Messagebox.show_error("Plato no encontrado", "Error")
            return None
    
    def edit_selected_dish(self):
        dish = self.get_selected_dish()
        if not dish:
            return

        dish_id, old_name, old_price = dish

        win = ttk.Toplevel(title="✏️ Editar Plato")
        win.geometry("400x200")
        win.resizable(False, False)
        win.transient(self.root)
        win.grab_set()

        main_frame = ttk.Frame(win, padding=20)
        main_frame.pack(fill="both", expand=True)

        name_input = LabeledEntry(main_frame, "Nombre del Plato", initial_value=old_name)
        price_input = LabeledEntry(main_frame, "Precio de Venta", initial_value=str(old_price))

        def save_edit():
            try:
                name = name_input.get().strip()
                price = float(price_input.get())
                if not name:
                    raise ValueError("Nombre obligatorio")
                
                self.dish_model.update_dish(name, price, dish_id)
                self.load_dishes()
                ttk.dialogs.Messagebox.show_info("Plato actualizado", "Éxito")
                win.destroy()
            except Exception as e:
                logger.error(f"Error al editar plato: {e}")
                ttk.dialogs.Messagebox.show_error("Error al guardar cambios", "Error")

        btn_frame = ttk.Frame(main_frame)
        btn_frame.pack(pady=20)
        ttk.Button(btn_frame, text="💾 Guardar", command=save_edit, bootstyle="success", width=15).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Cancelar", command=win.destroy, bootstyle="secondary", width=15).pack(side="left", padx=5)
        name_input.focus()

    # -------------------- PRODUCTOS (INSUMOS) --------------------
    def get_selected_product(self):
        """Devuelve (id, name, quantity, unit, cost_per_unit, sellable) del insumo seleccionado"""
        selection = self.tree_products.selection()
        if not selection:
            ttk.dialogs.Messagebox.show_warning("Selecciona un insumo", "Advertencia")
            return None

        item = selection[0]
        values = self.tree_products.item(item, "values")
        name = values[0]
        prod = self.product_model.get_by_name(name)
        if prod:
            return prod
        else:
            ttk.dialogs.Messagebox.show_error("Insumo no encontrado", "Error")
            return None

    def view_product_details(self):
        prod = self.get_selected_product()
        if not prod:
            return

        prod_id, name, qty, unit, cost, sellable = prod
        win = ttk.Toplevel(title=f"👁️ Detalles: {name}")
        win.geometry("360x220")
        win.transient(self.root)
        win.grab_set()

        card = Card(win, f"Insumo: {name}")
        ttk.Label(card, text=f"ID: {prod_id}").pack(anchor="w", padx=10, pady=4)
        ttk.Label(card, text=f"Cantidad: {qty} {unit}").pack(anchor="w", padx=10, pady=4)
        ttk.Label(card, text=f"Costo por unidad: ${cost:.2f}").pack(anchor="w", padx=10, pady=4)
        ttk.Label(card, text=f"Vendible: {'Sí' if sellable else 'No'}").pack(anchor="w", padx=10, pady=4)

        ttk.Button(card, text="Cerrar", command=win.destroy, style="Secondary.TButton").pack(pady=10)

    def edit_selected_product(self):
        prod = self.get_selected_product()
        if not prod:
            return

        prod_id, old_name, old_qty, old_unit, old_cost, old_sellable = prod

        win = ttk.Toplevel(title="✏️ Editar Insumo")
        win.geometry("420x320")
        win.resizable(False, False)
        win.transient(self.root)
        win.grab_set()

        main_frame = ttk.Frame(win, padding=16)
        main_frame.pack(fill="both", expand=True)

        name_input = LabeledEntry(main_frame, "Nombre del Insumo", initial_value=old_name)
        qty_input = LabeledEntry(main_frame, "Cantidad", initial_value=str(old_qty))
        # Unidad: usar combobox con unidades activas, incluir la unidad actual si no está en la lista
        try:
            units = self.unit_model.get_active_unit_names() or []
        except Exception:
            units = []
        if old_unit and old_unit not in units:
            units = [old_unit] + units
        unit_var = ttk.StringVar(value=old_unit or (units[0] if units else "unidad"))
        ttk.Label(main_frame, text="Unidad").pack(anchor="w")
        unit_cb = ttk.Combobox(main_frame, textvariable=unit_var, values=units, state="readonly")
        unit_cb.pack(fill="x", pady=(2, 8))
        cost_input = LabeledEntry(main_frame, "Costo por Unidad", initial_value=str(old_cost))
        sellable_var = ttk.IntVar(value=1 if old_sellable else 0)
        sellable_check = ttk.Checkbutton(main_frame, text="Vendible individualmente", variable=sellable_var)
        sellable_check.pack(anchor="w", pady=(6, 0))

        def save_edit():
            try:
                name = name_input.get().strip()
                qty = float(qty_input.get())
                unit = unit_var.get().strip() or "unidad"
                cost = float(cost_input.get())

                if not name:
                    ttk.dialogs.Messagebox.show_warning("El nombre es obligatorio", "Advertencia")
                    return

                if self.product_model.update_product(prod_id, name, qty, unit, cost, sellable_var.get()):
                    self.load_products()
                    ttk.dialogs.Messagebox.show_info("Insumo actualizado", "Éxito")
                    win.destroy()
                else:
                    ttk.dialogs.Messagebox.show_error("No se pudo actualizar", "Error")
            except ValueError:
                ttk.dialogs.Messagebox.show_error("Valores inválidos", "Error")

        btn_frame = ttk.Frame(main_frame)
        btn_frame.pack(pady=14)
        ttk.Button(btn_frame, text="💾 Guardar", command=save_edit, bootstyle="success", width=15).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Cancelar", command=win.destroy, bootstyle="secondary", width=15).pack(side="left", padx=5)
        name_input.focus()

    def delete_selected_product(self):
        prod = self.get_selected_product()
        if not prod:
            return

        prod_id, name, qty, unit, cost, sellable = prod

        confirm = ttk.dialogs.Messagebox.okcancel(
            f"¿Eliminar el insumo '{name}'?\n\n⚠️ Esta acción no se puede deshacer.",
            "Confirmar eliminación",
            parent=self.root
        )
        if confirm == "Cancel":
            return

        try:
            if self.product_model.delete_from_id(prod_id):
                self.load_products()
                ttk.dialogs.Messagebox.show_info("Insumo eliminado", "Éxito")
            else:
                ttk.dialogs.Messagebox.show_error("No se pudo eliminar el insumo", "Error")
        except Exception as e:
            logger.error(f"Error al eliminar insumo: {e}")
            ttk.dialogs.Messagebox.show_error("No se pudo eliminar el insumo", "Error")
    def delete_selected_dish(self):
        dish = self.get_selected_dish()
        if not dish:
            return

        dish_id, name, price = dish

        confirm = ttk.dialogs.Messagebox.okcancel(
            f"¿Eliminar el plato '{name}'?\n\n⚠️ Se eliminarán también sus ingredientes asociados.",
            "Confirmar eliminación",
            parent=self.root
        )
        if confirm == "Cancel":
            return

        try:
            self.dish_model.delete_from_id(dish_id)
            self.load_dishes()
            ttk.dialogs.Messagebox.show_info("Plato eliminado", "Éxito")
        except Exception as e:
            logger.error(f"Error al eliminar plato: {e}")
            ttk.dialogs.Messagebox.show_error("No se pudo eliminar el plato", "Error")

    def view_dish_ingredients(self):
        dish = self.get_selected_dish()
        if not dish:
            return

        dish_id, name, price = dish
        ingredients = self.dish_model.get_ingredients_for_dish(dish_id)

        win = ttk.Toplevel(title=f"👁️ Ingredientes de: {name}")
        win.geometry("400x300")
        win.transient(self.root)
        win.grab_set()

        card = Card(win, f"Insumos para '{name}'")

        if not ingredients:
            ttk.Label(card, text="Este plato no requiere insumos.").pack(pady=20)
        else:
            for ing in ingredients:
                prod_id, prod_name, qty_needed, unit, current_stock = ing
                text = f"• {prod_name}: {qty_needed} {unit} (stock actual: {current_stock} {unit})"
                ttk.Label(card, text=text, anchor="w").pack(fill="x", padx=10, pady=2)

        ttk.Button(card, text="Cerrar", command=win.destroy, style="Secondary.TButton").pack(pady=10)
    def products_and_dishes_window(self):
        logger.info("Opening products_and_dishes_window")
        self.clear_window()
        card = Card(self.root, "📦 Gestión de Productos")

        # Crear el Notebook (tabs)
        notebook = ttk.Notebook(card)
        notebook.pack(fill="both", expand=True, padx=10, pady=10)

        # Pestaña 1: Insumos
        insumos_frame = ttk.Frame(notebook)
        notebook.add(insumos_frame, text="🧂 Insumos")

        columns_prod = ("Nombre", "Cantidad", "Unidad", "Costo Unitario", "Vendible")
        self.tree_products = ttk.Treeview(insumos_frame, columns=columns_prod, show="headings", height=10)
        self.tree_products.bind("<Button-3>", self.show_product_context_menu)  # Clic derecho
        self.create_product_context_menu()
        for col in columns_prod:
            self.tree_products.heading(col, text=col)
            self.tree_products.column(col, anchor="center", width=100)
        self.tree_products.pack(fill="both", expand=True, pady=(0, 10))

        scrollbar_prod = ttk.Scrollbar(insumos_frame, orient="vertical", command=self.tree_products.yview)
        self.tree_products.configure(yscroll=scrollbar_prod.set)
        scrollbar_prod.pack(side="right", fill="y")

        self.load_products()

        btn_frame_prod = ttk.Frame(insumos_frame)
        btn_frame_prod.pack(fill="x", pady=(0, 10))
        ModernButton(btn_frame_prod, "➕ Agregar Insumo", self.add_product_window)
        BackButton(btn_frame_prod, self.admin_window)

        # Pestaña 2: Platos
        platos_frame = ttk.Frame(notebook)
        notebook.add(platos_frame, text="🍕 Platos")

        columns_dish = ("Nombre", "Precio Venta")
        self.tree_dishes = ttk.Treeview(platos_frame, columns=columns_dish, show="headings", height=10)
        self.tree_dishes.bind("<Button-3>", self.show_dish_context_menu)  # Clic derecho
        self.create_dish_context_menu()  # Crear el menú

        for col in columns_dish:
            self.tree_dishes.heading(col, text=col)
            self.tree_dishes.column(col, anchor="center", width=200)
        self.tree_dishes.pack(fill="both", expand=True, pady=(0, 10))

        scrollbar_dish = ttk.Scrollbar(platos_frame, orient="vertical", command=self.tree_dishes.yview)
        self.tree_dishes.configure(yscroll=scrollbar_dish.set)
        scrollbar_dish.pack(side="right", fill="y")

        self.load_dishes()

        btn_frame_dish = ttk.Frame(platos_frame)
        btn_frame_dish.pack(fill="x", pady=(0, 10))
        ModernButton(btn_frame_dish, "➕ Agregar Plato", self.add_dish_window)
        BackButton(btn_frame_dish, self.admin_window)

    def load_products(self):
        logger.info("Loading products into treeview")
        for item in self.tree_products.get_children():
            self.tree_products.delete(item)

        products = self.product_model.get_all()
        for row in products:
            # row: (id, name, quantity, unit, cost_per_unit, sellable)
            vendible = "Sí" if len(row) > 5 and row[5] else "No"
            self.tree_products.insert("", "end", values=(row[1], row[2], row[3], f"${row[4]:.2f}", vendible))

    def add_product_window(self):
        logger.info("Opening Add Product window")
        try:
            # Use the standard tkinter Toplevel instead of ttkbootstrap's
            # wrapper. Some environments have caused ttkbootstrap's
            # Toplevel to set attributes that hang the event loop.
            win = _tk.Toplevel(self.root)
            win.title("➕ Agregar Insumo")
            win.geometry("400x400")
            win.resizable(False, False)
            win.transient(self.root)
            try:
                win.focus_set()
            except Exception:
                logger.debug("Could not focus add product window")
        except Exception as e:
            logger.error(f"Failed to create add product Toplevel: {e}")
            return

        logger.info("Creating add product main frame")
        main_frame = ttk.Frame(win, padding=20)
        main_frame.pack(fill="both", expand=True)

        # Header
        header = ttk.Label(main_frame, text="Añadir nuevo Insumo", font=(None, 14, "bold"))
        header.pack(pady=(0, 8))

        # Inputs en grid para mejor composición visual
        form_frame = ttk.Frame(main_frame)
        form_frame.pack(fill="x", pady=4)

        logger.info("Creating input fields for new product")
        name_input = LabeledEntry(form_frame, "Nombre del Insumo")
        logger.info("Created name_input")
        qty_input = LabeledEntry(form_frame, "Cantidad Inicial")
        logger.info("Created qty_input")
        # Unidad: cargar las unidades permitidas desde la DB y mostrarlas en un Combobox
        try:
            units = self.unit_model.get_active_unit_names() or []
        except Exception:
            units = []
        unit_var = ttk.StringVar(value=units[0] if units else "unidad")
        ttk.Label(form_frame, text="Unidad").pack(anchor="w")
        unit_cb = ttk.Combobox(form_frame, textvariable=unit_var, values=units, state="readonly")
        unit_cb.pack(fill="x", pady=(2, 8))
        logger.info("Created unit combobox for add product")
        cost_input = LabeledEntry(form_frame, "Costo por Unidad")
        logger.info("Created cost_input")

        sellable_var = ttk.IntVar(value=0)
        sellable_check = ttk.Checkbutton(main_frame, text="Vendible individualmente", variable=sellable_var)
        sellable_check.pack(anchor="w", pady=(6, 6))
        logger.info("Created sellable checkbox")

        def save_product():
            try:
                name = name_input.get().strip()
                qty = float(qty_input.get())
                unit = unit_var.get().strip() or "unidad"
                cost = float(cost_input.get())

                if not name:
                    ttk.dialogs.Messagebox.show_warning("El nombre es obligatorio", "Advertencia")
                    return

                if self.product_model.add(name, qty, unit, cost, sellable=sellable_var.get()):
                    logger.info(f"Product saved via UI: {name}")
                    self.load_products()
                    ttk.dialogs.Messagebox.show_info("Insumo agregado correctamente", "Éxito")
                    try:
                        win.destroy()
                    except Exception:
                        logger.debug("Could not destroy add product window cleanly")
                else:
                    ttk.dialogs.Messagebox.show_error("Error al guardar", "Error")

            except ValueError:
                ttk.dialogs.Messagebox.show_error("Valores numéricos inválidos", "Error")

        btn_frame = ttk.Frame(main_frame)
        btn_frame.pack(pady=20)
        try:
            # Use plain tkinter buttons here to avoid potential ttkbootstrap
            # styling/initialization issues that can hang in some envs.
            _tk.Button(btn_frame, text="💾 Guardar", command=save_product, width=15).pack(side="left", padx=5)
            _tk.Button(btn_frame, text="Cancelar", command=win.destroy, width=15).pack(side="left", padx=5)
            logger.info("Add product buttons created (tk.Button)")
        except Exception as e:
            logger.error(f"Error creating add product buttons: {e}")

        # Ensure the new window is visible and on top
        try:
            win.update_idletasks()
            win.deiconify()
            win.lift()
        except Exception:
            logger.debug("Could not force window to front")

        name_input.focus()

    # -------------------- PLATOS --------------------
    def dishes_window(self):
        self.clear_window()
        card = Card(self.root, "🍽️ Gestión de Platos")

        columns = ("Nombre", "Precio Venta")
        self.tree_dishes = ttk.Treeview(card, columns=columns, show="headings", height=10)
        for col in columns:
            self.tree_dishes.heading(col, text=col)
            self.tree_dishes.column(col, anchor="center", width=200)

        self.tree_dishes.pack(fill="both", expand=True, pady=10)

        scrollbar = ttk.Scrollbar(card, orient="vertical", command=self.tree_dishes.yview)
        self.tree_dishes.configure(yscroll=scrollbar.set)
        scrollbar.pack(side="right", fill="y")

        self.load_dishes()

        ModernButton(card, "➕ Agregar Plato", self.add_dish_window)
        BackButton(card, self.admin_window)

    def load_dishes(self):
        for item in self.tree_dishes.get_children():
            self.tree_dishes.delete(item)

        dishes = self.dish_model.get_all_dishes()
        for row in dishes:
            self.tree_dishes.insert("", "end", values=(row[1], f"${row[2]:.2f}"))

    def add_dish_window(self):
        logger.info("Opening Add Dish window")
        win = ttk.Toplevel(title="➕ Agregar Plato")
        win.geometry("400x300")
        win.resizable(False, False)
        win.transient(self.root)
        win.grab_set()

        main_frame = ttk.Frame(win, padding=20)
        main_frame.pack(fill="both", expand=True)

        name_input = LabeledEntry(main_frame, "Nombre del Plato")
        price_input = LabeledEntry(main_frame, "Precio de Venta")

        def save_dish():
            try:
                name = name_input.get().strip()
                price = float(price_input.get())

                if not name:
                    ttk.dialogs.Messagebox.show_warning("El nombre es obligatorio", "Advertencia")
                    return

                dish_id = self.dish_model.add_dish(name, price)
                if dish_id:
                    logger.info(f"Dish created via UI: {name} (ID {dish_id})")
                    self.open_ingredients_window(dish_id, name)
                    win.destroy()
                    self.load_dishes()
                else:
                    ttk.dialogs.Messagebox.show_error("Error al crear plato", "Error")

            except ValueError:
                ttk.dialogs.Messagebox.show_error("Precio inválido", "Error")

        btn_frame = ttk.Frame(main_frame)
        btn_frame.pack(pady=20)
        ttk.Button(btn_frame, text="💾 Crear Plato", command=save_dish, bootstyle="success", width=15).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Cancelar", command=win.destroy, bootstyle="secondary", width=15).pack(side="left", padx=5)

        name_input.focus()

    def open_ingredients_window(self, dish_id, dish_name):
        win = ttk.Toplevel(title=f"🧂 Ingredientes para: {dish_name}")
        win.geometry("500x400")
        win.transient(self.root)
        win.grab_set()

        card = Card(win, f"Agrega insumos para '{dish_name}'")

        products = self.product_model.get_all()
        if not products:
            ttk.Label(card, text="No hay insumos creados. Crea primero en 'Productos'.", foreground="red").pack(pady=10)
            ttk.Button(card, text="Cerrar", command=win.destroy, style="Secondary.TButton").pack(pady=10)
            return

        canvas = ttk.Canvas(card)
        scrollbar = ttk.Scrollbar(card, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)

        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        entries = []

        for product in products:
            # product: (id, name, quantity, unit, cost_per_unit, sellable)
            prod_id, name, qty, unit, cost, _sellable = product
            frame = ttk.Frame(scrollable_frame)
            frame.pack(fill="x", padx=5, pady=2)

            ttk.Label(frame, text=f"{name} ({qty} {unit})", width=25, anchor="w").pack(side="left")
            entry = ttk.Entry(frame, width=10)
            entry.pack(side="left", padx=5)
            ttk.Label(frame, text=unit, width=10).pack(side="left")
            entries.append((prod_id, entry))

        def save_ingredients():
            for product_id, entry in entries:
                qty_text = entry.get().strip()
                if qty_text:
                    try:
                        qty_needed = float(qty_text)
                        if qty_needed > 0:
                            self.dish_model.add_ingredient_to_dish(dish_id, product_id, qty_needed)
                    except ValueError:
                        pass

            ttk.dialogs.Messagebox.show_info("Ingredientes guardados", "Éxito")
            win.destroy()

        ttk.Button(card, text="💾 Guardar Ingredientes", command=save_ingredients, bootstyle="success").pack(pady=10)
        ttk.Button(card, text="Cerrar", command=win.destroy, bootstyle="secondary").pack()

    # -------------------- VENTAS --------------------
    def sales_window(self):
        self.clear_window()
        card = Card(self.root, "💵 Registrar Venta de Plato")

        dishes = self.dish_model.get_all_dishes()
        if not dishes:
            ttk.dialogs.Messagebox.show_warning("No hay platos creados", "Advertencia")
            self.employee_window()
            return

        # Prepare both dishes and sellable products lists
        dish_names = [f"{d[1]} - ${d[2]:.2f}" for d in dishes]
        products = self.product_model.get_all()
        sellable_products = [p for p in products if len(p) > 5 and p[5]]
        product_names = [f"{p[1]} - ${p[4]:.2f}" for p in sellable_products]

        sell_type = ttk.StringVar(value="dish")
        frame_type = ttk.Frame(card)
        frame_type.pack(fill="x", padx=10, pady=(10, 0))
        ttk.Radiobutton(frame_type, text="Plato", variable=sell_type, value="dish").pack(side="left", padx=5)
        ttk.Radiobutton(frame_type, text="Insumo (vendible)", variable=sell_type, value="product").pack(side="left", padx=5)

        # Single combobox whose values change depending on sell_type
        selection_var = ttk.StringVar()
        selection_cb = ttk.Combobox(card, textvariable=selection_var, state="readonly", width=60)
        selection_cb.pack(pady=5)

        def refresh_selection(*_):
            if sell_type.get() == 'dish':
                selection_cb['values'] = dish_names
                if dish_names:
                    selection_var.set(dish_names[0])
            else:
                selection_cb['values'] = product_names
                if product_names:
                    selection_var.set(product_names[0])

        sell_type.trace_add('write', refresh_selection)
        refresh_selection()

        qty_input = LabeledEntry(card, "Cantidad a vender")

        def register_sale():
            try:
                # Determine whether selling dish or product
                qty = int(qty_input.get())
                if qty <= 0:
                    ttk.dialogs.Messagebox.show_warning("Cantidad debe ser mayor a 0", "Advertencia")
                    return

                if sell_type.get() == 'dish':
                    selected_idx = self._get_index_in_list(selection_var.get(), dish_names)
                    if selected_idx == -1:
                        ttk.dialogs.Messagebox.show_warning("Selecciona un plato", "Advertencia")
                        return
                    dish_id, dish_name, sale_price = dishes[selected_idx]

                    ingredients = self.dish_model.get_ingredients_for_dish(dish_id)
                    for prod_id, prod_name, qty_needed, unit, current_stock in ingredients:
                        required = qty_needed * qty
                        if current_stock < required:
                            ttk.dialogs.Messagebox.show_error(f"Stock insuficiente de '{prod_name}'\nNecesitas {required} {unit}, tienes {current_stock}", "Error")
                            return

                    total = qty * sale_price
                    ingredients_used = [(prod_id, qty_needed) for prod_id, _, qty_needed, _, _ in ingredients]

                    if self.sale_model.register(dish_id, dish_name, qty, total, ingredients_used, is_product=False):
                        ttk.dialogs.Messagebox.show_info(f"Venta exitosa\nTotal: ${total:.2f}", "Éxito")
                        self.employee_window()
                    else:
                        ttk.dialogs.Messagebox.show_error("Error al registrar venta", "Error")
                else:
                    selected_idx = self._get_index_in_list(selection_var.get(), product_names)
                    if selected_idx == -1:
                        ttk.dialogs.Messagebox.show_warning("Selecciona un insumo vendible", "Advertencia")
                        return
                    prod_id, prod_name, current_stock, unit, cost_per_unit, sellable = sellable_products[selected_idx]

                    if current_stock < qty:
                        ttk.dialogs.Messagebox.show_error(f"Stock insuficiente de '{prod_name}'\nNecesitas {qty} {unit}, tienes {current_stock}", "Error")
                        return

                    sale_price = cost_per_unit
                    total = qty * sale_price
                    ingredients_used = [(prod_id, 1)]

                    if self.sale_model.register(prod_id, prod_name, qty, total, ingredients_used, is_product=True):
                        ttk.dialogs.Messagebox.show_info(f"Venta exitosa\nTotal: ${total:.2f}", "Éxito")
                        self.employee_window()
                    else:
                        ttk.dialogs.Messagebox.show_error("Error al registrar venta", "Error")

            except ValueError:
                ttk.dialogs.Messagebox.show_error("Cantidad inválida", "Error")
            except Exception as e:
                from utils.logger import logger
                logger.error(f"Error inesperado: {e}")
                ttk.dialogs.Messagebox.show_error("Error inesperado", "Error")

        ModernButton(card, "✅ Registrar Venta", register_sale, style="success")
        BackButton(card, self.employee_window)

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
        self.clear_window()
        card = Card(self.root, "📈 Reporte de Ganancias Reales")

        self.db = db
        self.db.cur.execute("SELECT SUM(total) FROM sales")
        total_sales = self.db.cur.fetchone()[0] or 0

        # Cost from dishes: sum of cost_per_unit * qty_needed * sold_qty
        self.db.cur.execute("""
            SELECT SUM(p.cost_per_unit * di.quantity_needed * s.quantity)
            FROM sales s
            JOIN dish_ingredients di ON s.dish_id = di.dish_id
            JOIN products p ON di.product_id = p.id
            WHERE s.dish_id IS NOT NULL AND s.dish_id != 0
        """)
        total_cost_dishes = self.db.cur.fetchone()[0] or 0

        # Cost from direct product sales: cost_per_unit * sold_qty
        self.db.cur.execute("""
            SELECT SUM(p.cost_per_unit * s.quantity)
            FROM sales s
            JOIN products p ON s.product_id = p.id
            WHERE s.product_id IS NOT NULL
        """)
        total_cost_products = self.db.cur.fetchone()[0] or 0

        total_cost = total_cost_dishes + total_cost_products

        profit = total_sales - total_cost

        ttk.Label(card, text="📊 Resumen Financiero Real").pack(pady=10)

        info_frame = ttk.Frame(card)
        info_frame.pack(pady=10)

        labels = [
            ("Ingresos por Ventas", f"${total_sales:.2f}"),
            ("Costo de Insumos Usados", f"${total_cost:.2f}"),
            ("Ganancias Reales", f"${profit:.2f}"),
        ]

        for i, (label, value) in enumerate(labels):
            ttk.Label(info_frame, text=label + ":").grid(row=i, column=0, sticky="w", padx=10, pady=5)
            color = "green" if i == 2 and profit > 0 else "black"
            ttk.Label(info_frame, text=value, foreground=color).grid(row=i, column=1, sticky="e", padx=10, pady=5)

        BackButton(card, self.admin_window)


# ===================== RUN APP =====================
if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('-p', '--port', type=int, help='Start RPC server only on given port (no UI)')
    args = parser.parse_args()

    if args.port:
        # RPC-only mode
        rpc_server = RPCServer(DB_PATH, host='127.0.0.1', port=args.port)
        rpc_server.start()
        logger.info(f"RPC-only mode: server started on port {args.port}")
        try:
            import time
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            rpc_server.stop()
    else:
        # Start server in background and launch the client UI
        rpc_server = RPCServer(DB_PATH, host='127.0.0.1', port=6000)
        rpc_server.start()
        # Launch the client UI from client.app
        try:
            from client.app import run_ui
            run_ui()
        except Exception:
            # Fallback to previous in-file UI if client.app not ready
            root = ttk.Window(themename="cosmo")
            app = PizzeriaApp(root)
            root.mainloop()
