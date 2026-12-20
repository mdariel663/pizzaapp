"""client/app_new.py — Nueva versión de la interfaz de PizzApp.

Reescritura completa de `client/app.py` con estas mejoras:

* Sin efectos secundarios al importar: el cliente RPC se crea bajo
  demanda (`create_rpc_client`), nunca a nivel de módulo.
* Sin configuración de `relief` en widgets ttkbootstrap (fix del
  TclError): todo el estilado usa `bootstyle`.
* Todas las ventanas y diálogos renderizan por completo: la ventana
  principal tiene geometría fija y minsize; los Toplevel usan
  geometría fija, `transient` y gestión limpia de `grab`.
* `report_window` usa `self.rpc` en vez de un global de módulo.
* El texto de la interfaz sigue en español.
"""

import tkinter as tk
import ttkbootstrap as ttk

from client.local_transport import LocalTransport
from client.services.dish_client import DishClient
from client.services.product_client import ProductClient
from client.services.sale_client import SaleClient
from client.services.unit_client import UnitClient
from client.services.user_client import UserClient
from components.buttons import BackButton, DangerButton, ModernButton
from components.cards import Card
from components.inputs import LabeledEntry
from components.styles import apply_styles
from modules.rpc_client import RPCClient
from utils.logger import logger

MAIN_GEOMETRY = "1000x700"
MAIN_MIN_SIZE = (900, 640)


def create_rpc_client(host: str = "127.0.0.1", port: int = 6000) -> RPCClient:
    """Crea el cliente RPC bajo demanda (sin efectos secundarios al importar)."""
    return RPCClient(host=host, port=port)


def _build_local_transport(
    product_service=None,
    unit_service=None,
    dish_service=None,
    sale_service=None,
    user_service=None,
) -> LocalTransport:
    """Construye un LocalTransport con servicios en SQLite en memoria (tests)."""
    from infrastructure.repositories.product_repository_sqlite import (
        SQLiteProductRepository,
    )
    from infrastructure.repositories.unit_repository_sqlite import SQLiteUnitRepository
    from infrastructure.repositories.dish_repository_sqlite import SQLiteDishRepository
    from infrastructure.repositories.sale_repository_sqlite import SQLiteSaleRepository
    from infrastructure.repositories.user_repository_sqlite import SQLiteUserRepository
    from application.services.product_service import ProductService as AppProductService
    from application.services.unit_service import UnitService as AppUnitService
    from application.services.dish_service import DishService as AppDishService
    from application.services.sale_service import SaleService as AppSaleService
    from application.services.user_service import UserService as AppUserService
    from modules.models.abs.database import DatabaseManager

    db = DatabaseManager(":memory:")

    prod_repo = SQLiteProductRepository(db)
    unit_repo = SQLiteUnitRepository(db)
    dish_repo = SQLiteDishRepository(db)
    sale_repo = SQLiteSaleRepository(db)
    user_repo = SQLiteUserRepository(db)

    prod_svc = (
        AppProductService(prod_repo) if product_service is None else product_service
    )
    unit_svc = AppUnitService(unit_repo) if unit_service is None else unit_service
    dish_svc = AppDishService(dish_repo) if dish_service is None else dish_service
    sale_svc = AppSaleService(sale_repo) if sale_service is None else sale_service
    user_svc = AppUserService(user_repo) if user_service is None else user_service

    return LocalTransport(
        {
            "product": prod_svc,
            "unit": unit_svc,
            "dish": dish_svc,
            "sale": sale_svc,
            "user": user_svc,
        }
    )


def _build_local_clients(
    product_service=None,
    unit_service=None,
    dish_service=None,
    sale_service=None,
    user_service=None,
):
    """Devuelve `(transport, facades)` para el modo `--local`.

    `transport` es el LocalTransport (API `call` tipo RPC) y `facades` es
    un dict de clientes de alto nivel: product, unit, dish, sale, user.
    """
    transport = _build_local_transport(
        product_service,
        unit_service,
        dish_service,
        sale_service,
        user_service,
    )
    facades = {
        "product": ProductClient(transport),
        "unit": UnitClient(transport),
        "dish": DishClient(transport),
        "sale": SaleClient(transport),
        "user": UserClient(transport),
    }
    return transport, facades


class PizzeriaApp:
    """Fachada de la aplicación: construye las facades de servicios y
    todas las ventanas. Todo el acceso RPC va por `self.rpc`."""

    def __init__(self, root, rpc_client):
        self.rpc = rpc_client
        self.root = root
        self.user_model = UserClient(rpc_client)
        self.unit_model = UnitClient(rpc_client)
        self.product_model = ProductClient(rpc_client)
        self.dish_model = DishClient(rpc_client)
        self.sale_model = SaleClient(rpc_client)

        self.root.title("PizzApp - Gestión de Pizzería")
        self.root.geometry(MAIN_GEOMETRY)
        self.root.minsize(*MAIN_MIN_SIZE)
        apply_styles(self.root)

        self.login_window()
        logger.info("Aplicación iniciada (UI nueva)")

    # -------------------- NAVEGACIÓN --------------------
    def clear_window(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    def _refresh(self):
        """Forza un redibujado parcial sin bloquear el bucle de eventos."""
        try:
            self.root.update_idletasks()
        except tk.TclError:
            logger.debug("No se pudo refrescar la ventana (ya destruida)")

    def _release_modal_toplevels(self):
        """Libera grabs modales y destruye Toplevels huérfanos.

        Se llama antes de cambiar de vista para que ninguna ventana
        modal invisible quede bloqueando la principal.
        """
        try:
            self.root.grab_release()
        except Exception:
            logger.debug("No había grab global o falló al liberarlo")

        try:
            for w in list(self.root.winfo_children()):
                if isinstance(w, ttk.Toplevel):
                    logger.info("Destruyendo Toplevel sobrante: %s", w)
                    w.destroy()
        except Exception:
            pass

    # -------------------- LOGIN --------------------
    def login_window(self):
        self._release_modal_toplevels()
        self.clear_window()

        card = Card(self.root, "🔐 Iniciar Sesión")
        self.username_input = LabeledEntry(card, "Usuario")
        self.password_input = LabeledEntry(card, "Contraseña", show="*")
        ModernButton(card, "Ingresar", self.check_login, style="success")
        self.root.bind("<Return>", lambda _e: self.check_login())
        self.username_input.focus()

    def check_login(self):
        username = self.username_input.get().strip()
        password = self.password_input.get()

        if not username or not password:
            ttk.dialogs.Messagebox.show_error(
                "Usuario y contraseña requeridos", "Error"
            )
            return

        if self.user_model.check_login(username, password):
            logger.info(
                "Usuario '%s' logueado correctamente como '%s'",
                username,
                self.user_model.role,
            )
            # Se usa `after` para evitar condiciones de redibujado que
            # pueden dejar la ventana en blanco.
            if self.user_model.role == "admin":
                self.root.after(50, self.admin_window)
            else:
                self.root.after(50, self.employee_window)
        else:
            logger.warning("Intento de login fallido para usuario: %s", username)
            ttk.dialogs.Messagebox.show_error("Credenciales incorrectas", "Error")

    # -------------------- PANELES --------------------
    def admin_window(self):
        self._release_modal_toplevels()
        self.clear_window()

        card = Card(self.root, "👑 Panel de Administrador")
        ModernButton(card, "📦 Productos y Platos", self.products_and_dishes_window)
        ModernButton(card, "📈 Reportes de Ganancias", self.report_window)
        DangerButton(card, "Cerrar sesión", self.login_window)
        self._refresh()

    def employee_window(self):
        self._release_modal_toplevels()
        self.clear_window()

        card = Card(self.root, "🧑‍🍳 Panel de Empleado")
        ModernButton(card, "💰 Registrar Venta", self.sales_window)
        DangerButton(card, "Cerrar sesión", self.login_window)
        self._refresh()

    # -------------------- MENÚS CONTEXTUALES --------------------
    def create_dish_context_menu(self):
        """Crea el menú contextual para la tabla de platos."""
        self.dish_context_menu = tk.Menu(self.root, tearoff=0)
        self.dish_context_menu.add_command(
            label="✏️ Editar", command=self.edit_selected_dish
        )
        self.dish_context_menu.add_command(
            label="👁️ Ver ingredientes", command=self.view_dish_ingredients
        )
        self.dish_context_menu.add_separator()
        self.dish_context_menu.add_command(
            label="🗑️ Eliminar",
            command=self.delete_selected_dish,
            foreground="red",
        )

    def create_product_context_menu(self):
        """Crea el menú contextual para la tabla de insumos (productos)."""
        self.product_context_menu = tk.Menu(self.root, tearoff=0)
        self.product_context_menu.add_command(
            label="✏️ Editar", command=self.edit_selected_product
        )
        self.product_context_menu.add_command(
            label="👁️ Ver detalles", command=self.view_product_details
        )
        self.product_context_menu.add_separator()
        self.product_context_menu.add_command(
            label="🗑️ Eliminar",
            command=self.delete_selected_product,
            foreground="red",
        )

    def show_dish_context_menu(self, event):
        """Muestra el menú contextual si hay un ítem seleccionado."""
        item = self.tree_dishes.identify_row(event.y)
        if item:
            self.tree_dishes.selection_set(item)
            self.dish_context_menu.post(event.x_root, event.y_root)

    def show_product_context_menu(self, event):
        """Muestra el menú contextual de insumos si hay un ítem seleccionado."""
        item = self.tree_products.identify_row(event.y)
        if item:
            self.tree_products.selection_set(item)
            self.product_context_menu.post(event.x_root, event.y_root)

    def _new_toplevel(self, title, width, height, resizable=False, modal=True):
        """Crea un Toplevel bien dimensionado y centrado bajo la principal."""
        win = ttk.Toplevel(self.root)
        win.title(title)
        win.geometry(f"{width}x{height}")
        win.resizable(resizable, resizable)
        win.transient(self.root)
        if modal:
            # `grab_set` exige que el Toplevel sea viewable; si la principal
            # aún no está mapeada (tests con withdraw, arranque tardío) falla
            # con "window not viewable". Se intenta de inmediato y, si no,
            # se programa tras 50 ms.
            try:
                win.update_idletasks()
                win.grab_set()
            except tk.TclError:
                win.after(50, lambda: win.grab_set() if win.winfo_exists() else None)
        try:
            # Centrar sobre la ventana principal
            self.root.update_idletasks()
            x = self.root.winfo_x() + (self.root.winfo_width() - width) // 2
            y = self.root.winfo_y() + (self.root.winfo_height() - height) // 2
            win.geometry(f"+{max(x, 0)}+{max(y, 0)}")
            win.lift()
        except Exception:
            logger.debug("No se pudo centrar el Toplevel: %s", title)
        return win

    # -------------------- SELECCION EN TABLAS --------------------
    def get_selected_dish(self):
        """Devuelve (dish_id, name, price) del plato seleccionado o None."""
        selection = self.tree_dishes.selection()
        if not selection:
            ttk.dialogs.Messagebox.show_warning("Selecciona un plato", "Advertencia")
            return None

        name = self.tree_dishes.item(selection[0], "values")[0]
        dish = self.dish_model.get_dish_by_name(name)
        if dish:
            return dish
        ttk.dialogs.Messagebox.show_error("Plato no encontrado", "Error")
        return None

    def get_selected_product(self):
        """Devuelve (id, name, qty, unit, cost, sellable) del insumo seleccionado."""
        selection = self.tree_products.selection()
        if not selection:
            ttk.dialogs.Messagebox.show_warning("Selecciona un insumo", "Advertencia")
            return None

        name = self.tree_products.item(selection[0], "values")[0]
        prod = self.product_model.get_by_name(name)
        if prod:
            return prod
        ttk.dialogs.Messagebox.show_error("Insumo no encontrado", "Error")
        return None

    def view_product_details(self):
        prod = self.get_selected_product()
        if not prod:
            return

        prod_id, name, qty, unit, cost, sellable = prod
        win = self._new_toplevel(f"👁️ Detalles: {name}", 380, 300)

        card = Card(win, f"Insumo: {name}")
        ttk.Label(card, text=f"ID: {prod_id}").pack(anchor="w", padx=10, pady=4)
        ttk.Label(card, text=f"Cantidad: {qty} {unit}").pack(
            anchor="w", padx=10, pady=4
        )
        ttk.Label(card, text=f"Costo por unidad: ${cost:.2f}").pack(
            anchor="w", padx=10, pady=4
        )
        ttk.Label(card, text=f"Vendible: {'Sí' if sellable else 'No'}").pack(
            anchor="w", padx=10, pady=4
        )
        ttk.Button(
            card, text="Cerrar", command=win.destroy, bootstyle="secondary"
        ).pack(pady=10)

    def edit_selected_product(self):
        prod = self.get_selected_product()
        if not prod:
            return

        prod_id, old_name, old_qty, old_unit, old_cost, old_sellable = prod
        win = self._new_toplevel("✏️ Editar Insumo", 420, 380)

        main_frame = ttk.Frame(win, padding=16)
        main_frame.pack(fill="both", expand=True)

        name_input = LabeledEntry(
            main_frame, "Nombre del Insumo", initial_value=old_name
        )
        qty_input = LabeledEntry(main_frame, "Cantidad", initial_value=str(old_qty))

        try:
            units = self.unit_model.get_active_unit_names() or []
        except Exception:
            units = []
        if old_unit and old_unit not in units:
            units = [old_unit] + units
        unit_var = ttk.StringVar(value=old_unit or (units[0] if units else "unidad"))
        ttk.Label(main_frame, text="Unidad").pack(anchor="w")
        unit_cb = ttk.Combobox(
            main_frame, textvariable=unit_var, values=units, state="readonly"
        )
        unit_cb.pack(fill="x", pady=(2, 8))

        cost_input = LabeledEntry(
            main_frame, "Costo por Unidad", initial_value=str(old_cost)
        )
        sellable_var = ttk.IntVar(value=1 if old_sellable else 0)
        ttk.Checkbutton(
            main_frame,
            text="Vendible individualmente",
            variable=sellable_var,
        ).pack(anchor="w", pady=(6, 0))

        def save_edit():
            try:
                name = name_input.get().strip()
                qty = float(qty_input.get())
                unit = unit_var.get().strip() or "unidad"
                cost = float(cost_input.get())

                if not name:
                    ttk.dialogs.Messagebox.show_warning(
                        "El nombre es obligatorio", "Advertencia"
                    )
                    return

                if self.product_model.update_product(
                    prod_id, name, qty, unit, cost, sellable_var.get()
                ):
                    self.load_products()
                    ttk.dialogs.Messagebox.show_info("Insumo actualizado", "Éxito")
                    win.destroy()
                else:
                    ttk.dialogs.Messagebox.show_error("No se pudo actualizar", "Error")
            except ValueError:
                ttk.dialogs.Messagebox.show_error("Valores inválidos", "Error")

        self._dialog_buttons(main_frame, "💾 Guardar", save_edit, win.destroy)
        name_input.focus()

    def delete_selected_product(self):
        prod = self.get_selected_product()
        if not prod:
            return

        prod_id, name, *_ = prod

        confirm = ttk.dialogs.Messagebox.okcancel(
            f"¿Eliminar el insumo '{name}'?\n\n⚠️ Esta acción no se puede deshacer.",
            "Confirmar eliminación",
            parent=self.root,
        )
        if confirm == "Cancel":
            return

        try:
            if self.product_model.delete_from_id(prod_id):
                self.load_products()
                ttk.dialogs.Messagebox.show_info("Insumo eliminado", "Éxito")
            else:
                ttk.dialogs.Messagebox.show_error(
                    "No se pudo eliminar el insumo", "Error"
                )
        except Exception as e:
            logger.error("Error al eliminar insumo: %s", e)
            ttk.dialogs.Messagebox.show_error("No se pudo eliminar el insumo", "Error")

    def edit_selected_dish(self):
        dish = self.get_selected_dish()
        if not dish:
            return

        dish_id, old_name, old_price = dish
        win = self._new_toplevel("✏️ Editar Plato", 400, 260)

        main_frame = ttk.Frame(win, padding=20)
        main_frame.pack(fill="both", expand=True)

        name_input = LabeledEntry(
            main_frame, "Nombre del Plato", initial_value=old_name
        )
        price_input = LabeledEntry(
            main_frame, "Precio de Venta", initial_value=str(old_price)
        )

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
                logger.error("Error al editar plato: %s", e)
                ttk.dialogs.Messagebox.show_error("Error al guardar cambios", "Error")

        self._dialog_buttons(main_frame, "💾 Guardar", save_edit, win.destroy)
        name_input.focus()

    def delete_selected_dish(self):
        dish = self.get_selected_dish()
        if not dish:
            return

        dish_id, name, _price = dish

        confirm = ttk.dialogs.Messagebox.okcancel(
            f"¿Eliminar el plato '{name}'?\n\n"
            "⚠️ Se eliminarán también sus ingredientes asociados.",
            "Confirmar eliminación",
            parent=self.root,
        )
        if confirm == "Cancel":
            return

        try:
            self.dish_model.delete_from_id(dish_id)
            self.load_dishes()
            ttk.dialogs.Messagebox.show_info("Plato eliminado", "Éxito")
        except Exception as e:
            logger.error("Error al eliminar plato: %s", e)
            ttk.dialogs.Messagebox.show_error("No se pudo eliminar el plato", "Error")

    def view_dish_ingredients(self):
        dish = self.get_selected_dish()
        if not dish:
            return

        dish_id, name, _price = dish
        ingredients = self.dish_model.get_ingredients_for_dish(dish_id)

        win = self._new_toplevel(f"👁️ Ingredientes de: {name}", 520, 380)
        card = Card(win, f"Insumos para '{name}'")

        if not ingredients:
            ttk.Label(card, text="Este plato no requiere insumos.").pack(pady=20)
        else:
            for ing in ingredients:
                _prod_id, prod_name, qty_needed, unit, current_stock = ing
                text = (
                    f"• {prod_name}: {qty_needed} {unit} "
                    f"(stock actual: {current_stock} {unit})"
                )
                ttk.Label(card, text=text, anchor="w").pack(fill="x", padx=10, pady=2)

        ttk.Button(
            card, text="Cerrar", command=win.destroy, bootstyle="secondary"
        ).pack(pady=10)

    @staticmethod
    def _dialog_buttons(parent, save_text, save_cmd, cancel_cmd):
        """Botones Guardar/Cancelar estándar para diálogos."""
        btn_frame = ttk.Frame(parent)
        btn_frame.pack(pady=14)
        ttk.Button(
            btn_frame,
            text=save_text,
            command=save_cmd,
            bootstyle="success",
            width=15,
        ).pack(side="left", padx=5)
        ttk.Button(
            btn_frame,
            text="Cancelar",
            command=cancel_cmd,
            bootstyle="secondary",
            width=15,
        ).pack(side="left", padx=5)

    # -------------------- PRODUCTOS (INSUMOS) Y PLATOS --------------------
    def products_and_dishes_window(self):
        self._release_modal_toplevels()
        self.clear_window()

        card = Card(self.root, "📦 Gestión de Productos")

        notebook = ttk.Notebook(card)
        notebook.pack(fill="both", expand=True, padx=10, pady=10)

        # Pestaña 1: Insumos
        insumos_frame = ttk.Frame(notebook)
        notebook.add(insumos_frame, text="🧂 Insumos")

        columns_prod = ("Nombre", "Cantidad", "Unidad", "Costo Unitario", "Vendible")
        self.tree_products = ttk.Treeview(
            insumos_frame, columns=columns_prod, show="headings", height=10
        )
        self.tree_products.bind("<Button-3>", self.show_product_context_menu)
        self.create_product_context_menu()
        for col in columns_prod:
            self.tree_products.heading(col, text=col)
            self.tree_products.column(col, anchor="center", width=120)
        self.tree_products.pack(fill="both", expand=True, pady=(0, 4))

        scrollbar_prod = ttk.Scrollbar(
            insumos_frame, orient="vertical", command=self.tree_products.yview
        )
        self.tree_products.configure(yscrollcommand=scrollbar_prod.set)
        scrollbar_prod.pack(side="right", fill="y")

        self.load_products()

        btn_frame_prod = ttk.Frame(insumos_frame)
        btn_frame_prod.pack(fill="x", pady=(0, 10))
        ModernButton(
            btn_frame_prod, "➕ Agregar Insumo", self.add_product_window, style="info"
        )
        BackButton(btn_frame_prod, self.admin_window)

        # Pestaña 2: Platos
        platos_frame = ttk.Frame(notebook)
        notebook.add(platos_frame, text="🍕 Platos")

        columns_dish = ("Nombre", "Precio Venta")
        self.tree_dishes = ttk.Treeview(
            platos_frame, columns=columns_dish, show="headings", height=10
        )
        self.tree_dishes.bind("<Button-3>", self.show_dish_context_menu)
        self.create_dish_context_menu()
        for col in columns_dish:
            self.tree_dishes.heading(col, text=col)
            self.tree_dishes.column(col, anchor="center", width=250)
        self.tree_dishes.pack(fill="both", expand=True, pady=(0, 4))

        scrollbar_dish = ttk.Scrollbar(
            platos_frame, orient="vertical", command=self.tree_dishes.yview
        )
        self.tree_dishes.configure(yscrollcommand=scrollbar_dish.set)
        scrollbar_dish.pack(side="right", fill="y")

        self.load_dishes()

        btn_frame_dish = ttk.Frame(platos_frame)
        btn_frame_dish.pack(fill="x", pady=(0, 10))
        ModernButton(
            btn_frame_dish, "➕ Agregar Plato", self.add_dish_window, style="info"
        )
        BackButton(btn_frame_dish, self.admin_window)
        self._refresh()

    def load_products(self):
        for item in self.tree_products.get_children():
            self.tree_products.delete(item)

        products = self.product_model.get_all()
        for row in products:
            # row: (id, name, quantity, unit, cost_per_unit, sellable)
            vendible = "Sí" if len(row) > 5 and row[5] else "No"
            self.tree_products.insert(
                "",
                "end",
                values=(row[1], row[2], row[3], f"${row[4]:.2f}", vendible),
            )

    def add_product_window(self):
        win = self._new_toplevel("➕ Agregar Insumo", 460, 420)

        main_frame = ttk.Frame(win, padding=20)
        main_frame.pack(fill="both", expand=True)

        ttk.Label(
            main_frame, text="Añadir nuevo Insumo", font=("TkDefaultFont", 14, "bold")
        ).pack(pady=(0, 12))

        form_frame = ttk.Frame(main_frame)
        form_frame.pack(fill="x", pady=4)

        name_input = LabeledEntry(form_frame, "Nombre del Insumo")
        qty_input = LabeledEntry(form_frame, "Cantidad Inicial")

        try:
            units = self.unit_model.get_active_unit_names() or []
        except Exception:
            units = []
        unit_var = ttk.StringVar(value=units[0] if units else "unidad")
        ttk.Label(form_frame, text="Unidad").pack(anchor="w")
        unit_cb = ttk.Combobox(
            form_frame, textvariable=unit_var, values=units, state="readonly"
        )
        unit_cb.pack(fill="x", pady=(2, 8))

        cost_input = LabeledEntry(form_frame, "Costo por Unidad")

        sellable_var = ttk.IntVar(value=0)
        ttk.Checkbutton(
            main_frame,
            text="Vendible individualmente",
            variable=sellable_var,
        ).pack(anchor="w", pady=(6, 6))

        def save_product():
            try:
                name = name_input.get().strip()
                qty = float(qty_input.get())
                unit = unit_var.get().strip() or "unidad"
                cost = float(cost_input.get())

                if not name:
                    ttk.dialogs.Messagebox.show_warning(
                        "El nombre es obligatorio", "Advertencia"
                    )
                    return

                if self.product_model.add(
                    name, qty, unit, cost, sellable=sellable_var.get()
                ):
                    logger.info("Insumo guardado desde la UI: %s", name)
                    self.load_products()
                    ttk.dialogs.Messagebox.show_info(
                        "Insumo agregado correctamente", "Éxito"
                    )
                    win.destroy()
                else:
                    ttk.dialogs.Messagebox.show_error("Error al guardar", "Error")
            except ValueError:
                ttk.dialogs.Messagebox.show_error(
                    "Valores numéricos inválidos", "Error"
                )

        self._dialog_buttons(main_frame, "💾 Guardar", save_product, win.destroy)
        name_input.focus()

    # -------------------- PLATOS --------------------
    def load_dishes(self):
        for item in self.tree_dishes.get_children():
            self.tree_dishes.delete(item)

        dishes = self.dish_model.get_all_dishes()
        for row in dishes:
            self.tree_dishes.insert("", "end", values=(row[1], f"${row[2]:.2f}"))

    def add_dish_window(self):
        win = self._new_toplevel("➕ Agregar Plato", 420, 280)

        main_frame = ttk.Frame(win, padding=20)
        main_frame.pack(fill="both", expand=True)

        ttk.Label(
            main_frame,
            text="Crear nuevo Plato",
            font=("TkDefaultFont", 14, "bold"),
        ).pack(pady=(0, 12))

        name_input = LabeledEntry(main_frame, "Nombre del Plato")
        price_input = LabeledEntry(main_frame, "Precio de Venta")

        def save_dish():
            try:
                name = name_input.get().strip()
                price = float(price_input.get())

                if not name:
                    ttk.dialogs.Messagebox.show_warning(
                        "El nombre es obligatorio", "Advertencia"
                    )
                    return

                dish_id = self.dish_model.add_dish(name, price)
                if dish_id:
                    logger.info("Plato creado desde la UI: %s (ID %s)", name, dish_id)
                    self.load_dishes()
                    self.open_ingredients_window(dish_id, name)
                    win.destroy()
                else:
                    ttk.dialogs.Messagebox.show_error("Error al crear plato", "Error")
            except ValueError:
                ttk.dialogs.Messagebox.show_error("Precio inválido", "Error")

        self._dialog_buttons(main_frame, "💾 Crear Plato", save_dish, win.destroy)
        name_input.focus()

    def open_ingredients_window(self, dish_id, dish_name):
        win = self._new_toplevel(f"🧂 Ingredientes para: {dish_name}", 520, 420)

        card = Card(win, f"Agrega insumos para '{dish_name}'")

        products = self.product_model.get_all()
        if not products:
            ttk.Label(
                card,
                text="No hay insumos creados. Crea primero en 'Productos'.",
                foreground="red",
            ).pack(pady=10)
            ttk.Button(
                card, text="Cerrar", command=win.destroy, bootstyle="secondary"
            ).pack(pady=10)
            return

        canvas = ttk.Canvas(card)
        scrollbar = ttk.Scrollbar(card, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)

        def _on_configure(_e):
            canvas.configure(scrollregion=canvas.bbox("all"))

        scrollable_frame.bind("<Configure>", _on_configure)
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        entries = []
        for product in products:
            # product: (id, name, quantity, unit, cost_per_unit, sellable)
            prod_id, name, qty, unit, _cost, _sellable = product
            frame = ttk.Frame(scrollable_frame)
            frame.pack(fill="x", padx=5, pady=2)

            ttk.Label(frame, text=f"{name} ({qty} {unit})", width=25, anchor="w").pack(
                side="left"
            )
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
                            self.dish_model.add_ingredient_to_dish(
                                dish_id, product_id, qty_needed
                            )
                    except ValueError:
                        pass

            ttk.dialogs.Messagebox.show_info("Ingredientes guardados", "Éxito")
            win.destroy()

        ttk.Button(
            card,
            text="💾 Guardar Ingredientes",
            command=save_ingredients,
            bootstyle="success",
        ).pack(pady=10)
        ttk.Button(
            card, text="Cerrar", command=win.destroy, bootstyle="secondary"
        ).pack()

    # -------------------- VENTAS --------------------
    def sales_window(self):
        self._release_modal_toplevels()
        self.clear_window()

        card = Card(self.root, "💵 Registrar Venta")

        dishes = self.dish_model.get_all_dishes()
        products = self.product_model.get_all()
        sellable_products = [p for p in products if len(p) > 5 and p[5]]

        if not dishes and not sellable_products:
            ttk.dialogs.Messagebox.show_warning(
                "No hay platos ni insumos vendibles creados", "Advertencia"
            )
            self.employee_window()
            return

        dish_names = [f"{d[1]} - ${d[2]:.2f}" for d in dishes]
        product_names = [f"{p[1]} - ${p[4]:.2f}" for p in sellable_products]

        sell_type = ttk.StringVar(value="dish" if dishes else "product")
        frame_type = ttk.Frame(card)
        frame_type.pack(fill="x", padx=10, pady=(10, 0))
        ttk.Radiobutton(
            frame_type, text="Plato", variable=sell_type, value="dish"
        ).pack(side="left", padx=5)
        ttk.Radiobutton(
            frame_type,
            text="Insumo (vendible)",
            variable=sell_type,
            value="product",
        ).pack(side="left", padx=5)

        selection_var = ttk.StringVar()
        selection_cb = ttk.Combobox(
            card, textvariable=selection_var, state="readonly", width=60
        )
        selection_cb.pack(pady=5)

        def refresh_selection(*_):
            if sell_type.get() == "dish":
                selection_cb["values"] = dish_names
                if dish_names:
                    selection_var.set(dish_names[0])
            else:
                selection_cb["values"] = product_names
                if product_names:
                    selection_var.set(product_names[0])

        sell_type.trace_add("write", refresh_selection)
        refresh_selection()

        qty_input = LabeledEntry(card, "Cantidad a vender")

        def register_sale():
            try:
                qty = int(qty_input.get())
                if qty <= 0:
                    ttk.dialogs.Messagebox.show_warning(
                        "Cantidad debe ser mayor a 0", "Advertencia"
                    )
                    return

                if sell_type.get() == "dish":
                    idx = self._get_index_in_list(selection_var.get(), dish_names)
                    if idx == -1:
                        ttk.dialogs.Messagebox.show_warning(
                            "Selecciona un plato", "Advertencia"
                        )
                        return
                    dish_id, dish_name, sale_price = dishes[idx]

                    ingredients = self.dish_model.get_ingredients_for_dish(dish_id)
                    for (
                        prod_id,
                        prod_name,
                        qty_needed,
                        unit,
                        current_stock,
                    ) in ingredients:
                        required = qty_needed * qty
                        if current_stock < required:
                            ttk.dialogs.Messagebox.show_error(
                                f"Stock insuficiente de '{prod_name}'\n"
                                f"Necesitas {required} {unit}, "
                                f"tienes {current_stock}",
                                "Error",
                            )
                            return

                    total = qty * sale_price
                    ingredients_used = [
                        (prod_id, qty_needed)
                        for prod_id, _n, qty_needed, _u, _s in ingredients
                    ]
                    ok = self.sale_model.register(
                        dish_id,
                        dish_name,
                        qty,
                        total,
                        ingredients_used,
                        is_product=False,
                    )
                else:
                    idx = self._get_index_in_list(selection_var.get(), product_names)
                    if idx == -1:
                        ttk.dialogs.Messagebox.show_warning(
                            "Selecciona un insumo vendible", "Advertencia"
                        )
                        return
                    (
                        prod_id,
                        prod_name,
                        current_stock,
                        unit,
                        cost_per_unit,
                        _sellable,
                    ) = sellable_products[idx]

                    if current_stock < qty:
                        ttk.dialogs.Messagebox.show_error(
                            f"Stock insuficiente de '{prod_name}'\n"
                            f"Necesitas {qty} {unit}, tienes {current_stock}",
                            "Error",
                        )
                        return

                    total = qty * cost_per_unit
                    ingredients_used = [(prod_id, qty)]
                    ok = self.sale_model.register(
                        prod_id,
                        prod_name,
                        qty,
                        total,
                        ingredients_used,
                        is_product=True,
                    )

                if ok:
                    ttk.dialogs.Messagebox.show_info(
                        f"Venta exitosa\nTotal: ${total:.2f}", "Éxito"
                    )
                    self.employee_window()
                else:
                    ttk.dialogs.Messagebox.show_error(
                        "Error al registrar venta", "Error"
                    )

            except ValueError:
                ttk.dialogs.Messagebox.show_error("Cantidad inválida", "Error")
            except Exception as e:
                logger.error("Error inesperado al registrar venta: %s", e)
                ttk.dialogs.Messagebox.show_error("Error inesperado", "Error")

        ModernButton(card, "✅ Registrar Venta", register_sale, style="success")
        BackButton(card, self.employee_window)
        self._refresh()

    @staticmethod
    def _get_index_in_list(text, lst):
        """Devuelve el índice de `text` en `lst` o -1 si no coincide."""
        try:
            for i, v in enumerate(lst):
                if v == text:
                    return i
        except Exception:
            pass
        return -1

    # -------------------- REPORTES --------------------
    def report_window(self):
        self._release_modal_toplevels()
        self.clear_window()

        card = Card(self.root, "📈 Reporte de Ganancias Reales")
        ttk.Label(card, text="📊 Resumen Financiero Real").pack(pady=10)

        # El servidor es el dueño de la DB: se pide el resumen por RPC
        # usando el cliente de instancia (self.rpc), nunca un global.
        try:
            summary = self.rpc.call("report.summary") or {}
            total_sales = summary.get("total_sales", 0.0)
            total_cost = summary.get("total_cost", 0.0)
            profit = summary.get("profit", total_sales - total_cost)
        except Exception as e:
            logger.warning("No se pudo obtener el resumen de reportes: %s", e)
            total_sales = 0.0
            total_cost = 0.0
            profit = 0.0

        info_frame = ttk.Frame(card)
        info_frame.pack(pady=10)

        labels = [
            ("Ingresos por Ventas", f"${total_sales:.2f}"),
            ("Costo de Insumos Usados", f"${total_cost:.2f}"),
            ("Ganancias Reales", f"${profit:.2f}"),
        ]
        for i, (label, value) in enumerate(labels):
            ttk.Label(
                info_frame, text=label + ":", font=("TkDefaultFont", 11, "bold")
            ).grid(row=i, column=0, sticky="w", padx=10, pady=5)
            color = "green" if i == 2 and profit > 0 else "black"
            ttk.Label(info_frame, text=value, foreground=color).grid(
                row=i, column=1, sticky="e", padx=10, pady=5
            )

        BackButton(card, self.admin_window)
        self._refresh()


def run_ui(rpc_client=None, host: str = "127.0.0.1", port: int = 6000):
    """Lanza la UI. Si no se pasa un transporte, crea el RPC bajo demanda."""
    if rpc_client is None:
        rpc_client = create_rpc_client(host, port)

    try:
        root = ttk.Window(themename="cosmo")
    except Exception:
        root = tk.Tk()
        root.title("PizzApp - Gestión de Pizzería")

    PizzeriaApp(root, rpc_client)
    root.mainloop()


if __name__ == "__main__":
    import sys

    if "--local" in sys.argv:
        # Modo local: transportes en memoria, sin servidor RPC.
        transport, _facades = _build_local_clients()
        logger.info("Running with LocalTransport (in-memory DB). Use --rpc for server.")
        run_ui(transport)
    else:
        run_ui()
