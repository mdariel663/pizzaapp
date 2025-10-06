# main.py
import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from utils.logger import logger
from components.styles import apply_styles
from components.buttons import ModernButton, BackButton, DangerButton
from components.inputs import LabeledEntry
from components.cards import Card

# Modelos
from models.user import User
from models.product import Product
from models.dish import Dish
from models.sale import Sale

# Configuración DB
from modules.models.abs.database import Database
from modules.config import get_db_path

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

        ModernButton(card, "Ingresar", self.check_login, style="Success.TButton")
        self.username_input.focus()

    def check_login(self):
        username = self.username_input.get()
        password = self.password_input.get()

        if not username or not password:
            ttk.dialogs.Messagebox.show_error("Usuario y contraseña requeridos", "Error")
            return

        if self.user_model.check_login(username, password):
            logger.info(f"Usuario '{username}' logueado correctamente como '{self.user_model.role}'")
            if self.user_model.role == "admin":
                self.admin_window()
            else:
                self.employee_window()
        else:
            logger.warning(f"Intento de login fallido para usuario: {username}")
            ttk.dialogs.Messagebox.show_error("Credenciales incorrectas", "Error")

    # -------------------- ADMIN --------------------
    def admin_window(self):
        self.clear_window()
        card = Card(self.root, "👑 Panel de Administrador")

        # Reemplazar los dos botones por uno solo
        ModernButton(card, "📦 Productos", self.products_and_dishes_window)  # ← Nuevo método
        ModernButton(card, "📈 Reportes de Ganancias", self.report_window)
        DangerButton(card, "🚪 Cerrar sesión", self.login_window)
    
    # -------------------- EMPLEADO --------------------
    def employee_window(self):
        self.clear_window()
        card = Card(self.root, "🧑‍🍳 Panel de Empleado")

        ModernButton(card, "💰 Registrar Venta", self.sales_window)
        DangerButton(card, "🚪 Cerrar sesión", self.login_window)
    
    def create_dish_context_menu(self):
        """Crea el menú contextual para la tabla de platos"""
        self.dish_context_menu = ttk.Menu(self.root, tearoff=0)
        self.dish_context_menu.add_command(label="✏️ Editar", command=self.edit_selected_dish)
        self.dish_context_menu.add_command(label="👁️ Ver ingredientes", command=self.view_dish_ingredients)
        self.dish_context_menu.add_separator()
        self.dish_context_menu.add_command(label="🗑️ Eliminar", command=self.delete_selected_dish, foreground="red")
    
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
        ttk.Button(btn_frame, text="💾 Guardar", command=save_edit, style="Success.TButton", width=15).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Cancelar", command=win.destroy, style="Outline.Secondary.TButton", width=15).pack(side="left", padx=5)
        name_input.focus()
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
            ttk.Label(card, text="Este plato no requiere insumos.", font=("Helvetica", 11, "italic")).pack(pady=20)
        else:
            for ing in ingredients:
                prod_id, prod_name, qty_needed, unit, current_stock = ing
                text = f"• {prod_name}: {qty_needed} {unit} (stock actual: {current_stock} {unit})"
                ttk.Label(card, text=text, anchor="w").pack(fill="x", padx=10, pady=2)

        ttk.Button(card, text="Cerrar", command=win.destroy, style="Secondary.TButton").pack(pady=10)
    def products_and_dishes_window(self):
        self.clear_window()
        card = Card(self.root, "📦 Gestión de Productos")

        # Crear el Notebook (tabs)
        notebook = ttk.Notebook(card)
        notebook.pack(fill="both", expand=True, padx=10, pady=10)

        # Pestaña 1: Insumos
        insumos_frame = ttk.Frame(notebook)
        notebook.add(insumos_frame, text="🧂 Insumos")

        columns_prod = ("Nombre", "Cantidad", "Unidad", "Costo Unitario")
        self.tree_products = ttk.Treeview(insumos_frame, columns=columns_prod, show="headings", height=10)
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
        for item in self.tree_products.get_children():
            self.tree_products.delete(item)

        products = self.product_model.get_all()
        for row in products:
            self.tree_products.insert("", "end", values=(row[1], row[2], row[3], f"${row[4]:.2f}"))

    def add_product_window(self):
        win = ttk.Toplevel(title="➕ Agregar Insumo")
        win.geometry("400x400")
        win.resizable(False, False)
        win.transient(self.root)
        win.grab_set()

        main_frame = ttk.Frame(win, padding=20)
        main_frame.pack(fill="both", expand=True)

        name_input = LabeledEntry(main_frame, "Nombre del Insumo")
        qty_input = LabeledEntry(main_frame, "Cantidad Inicial")
        unit_input = LabeledEntry(main_frame, "Unidad (kg, L, unidad...)")
        cost_input = LabeledEntry(main_frame, "Costo por Unidad")

        def save_product():
            try:
                name = name_input.get().strip()
                qty = float(qty_input.get())
                unit = unit_input.get().strip() or "unidad"
                cost = float(cost_input.get())

                if not name:
                    ttk.dialogs.Messagebox.show_warning("El nombre es obligatorio", "Advertencia")
                    return

                if self.product_model.add(name, qty, unit, cost):
                    self.load_products()
                    ttk.dialogs.Messagebox.show_info("Insumo agregado correctamente", "Éxito")
                    win.destroy()
                else:
                    ttk.dialogs.Messagebox.show_error("Error al guardar", "Error")

            except ValueError:
                ttk.dialogs.Messagebox.show_error("Valores numéricos inválidos", "Error")

        btn_frame = ttk.Frame(main_frame)
        btn_frame.pack(pady=20)
        ttk.Button(btn_frame, text="💾 Guardar", command=save_product, style="Success.TButton", width=15).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Cancelar", command=win.destroy, style="Outline.Secondary.TButton", width=15).pack(side="left", padx=5)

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
                    self.open_ingredients_window(dish_id, name)
                    win.destroy()
                    self.load_dishes()
                else:
                    ttk.dialogs.Messagebox.show_error("Error al crear plato", "Error")

            except ValueError:
                ttk.dialogs.Messagebox.show_error("Precio inválido", "Error")

        btn_frame = ttk.Frame(main_frame)
        btn_frame.pack(pady=20)
        ttk.Button(btn_frame, text="💾 Crear Plato", command=save_dish, style="Success.TButton", width=15).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Cancelar", command=win.destroy, style="Outline.Secondary.TButton", width=15).pack(side="left", padx=5)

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
            prod_id, name, qty, unit, cost = product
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

        ttk.Button(card, text="💾 Guardar Ingredientes", command=save_ingredients, style="Success.TButton").pack(pady=10)
        ttk.Button(card, text="Cerrar", command=win.destroy, style="Secondary.TButton").pack()

    # -------------------- VENTAS --------------------
    def sales_window(self):
        self.clear_window()
        card = Card(self.root, "💵 Registrar Venta de Plato")

        dishes = self.dish_model.get_all_dishes()
        if not dishes:
            ttk.dialogs.Messagebox.show_warning("No hay platos creados", "Advertencia")
            self.employee_window()
            return

        dish_names = [f"{d[1]} - ${d[2]:.2f}" for d in dishes]
        dish_var = ttk.StringVar(value=dish_names[0])

        ttk.Label(card, text="Selecciona un plato:", font=("Helvetica", 10)).pack(anchor="w", padx=10, pady=(10, 0))
        dish_cb = ttk.Combobox(card, textvariable=dish_var, values=dish_names, state="readonly", width=40)
        dish_cb.pack(pady=5)

        qty_input = LabeledEntry(card, "Cantidad a vender")

        def register_sale():
            try:
                selected_idx = dish_cb.current()
                if selected_idx == -1:
                    ttk.dialogs.Messagebox.show_warning("Selecciona un plato", "Advertencia")
                    return

                dish_id, dish_name, sale_price = dishes[selected_idx]
                qty = int(qty_input.get())

                if qty <= 0:
                    ttk.dialogs.Messagebox.show_warning("Cantidad debe ser mayor a 0", "Advertencia")
                    return

                ingredients = self.dish_model.get_ingredients_for_dish(dish_id)
                for prod_id, prod_name, qty_needed, unit, current_stock in ingredients:
                    required = qty_needed * qty
                    if current_stock < required:
                        ttk.dialogs.Messagebox.show_error(f"Stock insuficiente de '{prod_name}'\nNecesitas {required} {unit}, tienes {current_stock}", "Error")
                        return

                total = qty * sale_price
                ingredients_used = [(prod_id, qty_needed) for prod_id, _, qty_needed, _, _ in ingredients]

                if self.sale_model.register(dish_id, dish_name, qty, total, ingredients_used):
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

        ModernButton(card, "✅ Registrar Venta", register_sale, style="Success.TButton")
        BackButton(card, self.employee_window)

    # -------------------- REPORTES --------------------
    def report_window(self):
        self.clear_window()
        card = Card(self.root, "📈 Reporte de Ganancias Reales")

        self.db = db
        self.db.cur.execute("SELECT SUM(total) FROM sales")
        total_sales = self.db.cur.fetchone()[0] or 0

        self.db.cur.execute("""
            SELECT SUM(p.cost_per_unit * di.quantity_needed * s.quantity) 
            FROM sales s
            JOIN dish_ingredients di ON s.dish_id = di.dish_id
            JOIN products p ON di.product_id = p.id
        """)
        total_cost = self.db.cur.fetchone()[0] or 0

        profit = total_sales - total_cost

        ttk.Label(card, text="📊 Resumen Financiero Real", font=("Helvetica", 14, "bold")).pack(pady=10)

        info_frame = ttk.Frame(card)
        info_frame.pack(pady=10)

        labels = [
            ("Ingresos por Ventas", f"${total_sales:.2f}"),
            ("Costo de Insumos Usados", f"${total_cost:.2f}"),
            ("Ganancias Reales", f"${profit:.2f}"),
        ]

        for i, (label, value) in enumerate(labels):
            ttk.Label(info_frame, text=label + ":", font=("Helvetica", 11)).grid(row=i, column=0, sticky="w", padx=10, pady=5)
            color = "green" if i == 2 and profit > 0 else "black"
            ttk.Label(info_frame, text=value, font=("Helvetica", 11, "bold"), foreground=color).grid(row=i, column=1, sticky="e", padx=10, pady=5)

        BackButton(card, self.admin_window)


# ===================== RUN APP =====================
if __name__ == "__main__":
    root = ttk.Window(themename="cosmo")
    app = PizzeriaApp(root)
    root.mainloop()
