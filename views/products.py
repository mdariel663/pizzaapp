import ttkbootstrap as ttk
from components.cards import Card
from components.buttons import ModernButton, BackButton
from components.inputs import LabeledEntry

from utils.logger import logger


def show_products_and_dishes(app):
    app.clear_window()
    card = Card(app.root, "📦 Gestión de Productos")

    notebook = ttk.Notebook(card)
    notebook.pack(fill="both", expand=True, padx=10, pady=10)

    # Insumos tab
    insumos_frame = ttk.Frame(notebook)
    notebook.add(insumos_frame, text="🧂 Insumos")

    columns_prod = ("Nombre", "Cantidad", "Unidad", "Costo Unitario", "Vendible")
    app.tree_products = ttk.Treeview(insumos_frame, columns=columns_prod, show="headings", height=10)
    for col in columns_prod:
        app.tree_products.heading(col, text=col)
        app.tree_products.column(col, anchor="center", width=100)
    app.tree_products.pack(fill="both", expand=True, pady=(0, 10))

    scrollbar_prod = ttk.Scrollbar(insumos_frame, orient="vertical", command=app.tree_products.yview)
    app.tree_products.configure(yscroll=scrollbar_prod.set)
    scrollbar_prod.pack(side="right", fill="y")

    # Load products
    _load_products(app)

    btn_frame_prod = ttk.Frame(insumos_frame)
    btn_frame_prod.pack(fill="x", pady=(0, 10))
    ModernButton(btn_frame_prod, "➕ Agregar Insumo", lambda: _add_product_window(app))
    BackButton(btn_frame_prod, app.admin_window)

    # Platos tab: reuse dishes view if desired
    from . import dishes as dishes_view
    platos_frame = ttk.Frame(notebook)
    notebook.add(platos_frame, text="🍕 Platos")

    columns_dish = ("Nombre", "Precio Venta")
    app.tree_dishes = ttk.Treeview(platos_frame, columns=columns_dish, show="headings", height=10)
    app.tree_dishes.bind("<Button-3>", lambda e: dishes_view.show_dish_context_menu(app, e))
    dishes_view.create_dish_context_menu(app)

    for col in columns_dish:
        app.tree_dishes.heading(col, text=col)
        app.tree_dishes.column(col, anchor="center", width=200)
    app.tree_dishes.pack(fill="both", expand=True, pady=(0, 10))

    scrollbar_dish = ttk.Scrollbar(platos_frame, orient="vertical", command=app.tree_dishes.yview)
    app.tree_dishes.configure(yscroll=scrollbar_dish.set)
    scrollbar_dish.pack(side="right", fill="y")

    dishes_view.load_dishes(app)

    btn_frame_dish = ttk.Frame(platos_frame)
    btn_frame_dish.pack(fill="x", pady=(0, 10))
    ModernButton(btn_frame_dish, "➕ Agregar Plato", lambda: dishes_view.add_dish_window(app))
    BackButton(btn_frame_dish, app.admin_window)


# --- helper functions for products tab ---
def _load_products(app):
    for item in app.tree_products.get_children():
        app.tree_products.delete(item)

    products = app.product_model.get_all()
    for row in products:
        vendible = "Sí" if len(row) > 5 and row[5] else "No"
        app.tree_products.insert("", "end", values=(row[1], row[2], row[3], f"${row[4]:.2f}", vendible))


def _add_product_window(app):
    win = ttk.Toplevel(title="➕ Agregar Insumo")
    win.geometry("400x400")
    win.resizable(False, False)
    win.transient(app.root)
    win.grab_set()

    main_frame = ttk.Frame(win, padding=20)
    main_frame.pack(fill="both", expand=True)

    name_input = LabeledEntry(main_frame, "Nombre del Insumo")
    qty_input = LabeledEntry(main_frame, "Cantidad Inicial")
    unit_input = LabeledEntry(main_frame, "Unidad (kg, L, unidad...)")
    cost_input = LabeledEntry(main_frame, "Costo por Unidad")

    sellable_var = ttk.IntVar(value=0)
    sellable_check = ttk.Checkbutton(main_frame, text="Vendible individualmente", variable=sellable_var)
    sellable_check.pack(anchor="w", pady=(6, 0))

    def save_product():
        try:
            name = name_input.get().strip()
            qty = float(qty_input.get())
            unit = unit_input.get().strip() or "unidad"
            cost = float(cost_input.get())

            if not name:
                ttk.dialogs.Messagebox.show_warning("El nombre es obligatorio", "Advertencia")
                return

            if app.product_model.add(name, qty, unit, cost, sellable=sellable_var.get()):
                _load_products(app)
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
