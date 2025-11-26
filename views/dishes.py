import ttkbootstrap as ttk
from components.cards import Card
from components.inputs import LabeledEntry
from components.buttons import ModernButton, BackButton
from utils.logger import logger


def create_dish_context_menu(app):
    app.dish_context_menu = ttk.Menu(app.root, tearoff=0)
    app.dish_context_menu.add_command(label="✏️ Editar", command=lambda: edit_selected_dish(app))
    app.dish_context_menu.add_command(label="👁️ Ver ingredientes", command=lambda: view_dish_ingredients(app))
    app.dish_context_menu.add_separator()
    app.dish_context_menu.add_command(label="🗑️ Eliminar", command=lambda: delete_selected_dish(app), foreground="red")


def show_dish_context_menu(app, event):
    item = app.tree_dishes.identify_row(event.y)
    if item:
        app.tree_dishes.selection_set(item)
        app.dish_context_menu.post(event.x_root, event.y_root)


def get_selected_dish(app):
    selection = app.tree_dishes.selection()
    if not selection:
        ttk.dialogs.Messagebox.show_warning("Selecciona un plato", "Advertencia")
        return None
    item = selection[0]
    values = app.tree_dishes.item(item, "values")
    name = values[0]
    dish = app.dish_model.get_dish_by_name(name)
    if dish:
        return dish
    else:
        ttk.dialogs.Messagebox.show_error("Plato no encontrado", "Error")
        return None


def edit_selected_dish(app):
    dish = get_selected_dish(app)
    if not dish:
        return
    dish_id, old_name, old_price = dish

    win = ttk.Toplevel(title="✏️ Editar Plato")
    win.geometry("400x200")
    win.resizable(False, False)
    win.transient(app.root)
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
            app.dish_model.update_dish(name, price, dish_id)
            load_dishes(app)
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


def delete_selected_dish(app):
    dish = get_selected_dish(app)
    if not dish:
        return
    dish_id, name, price = dish
    confirm = ttk.dialogs.Messagebox.okcancel(
        f"¿Eliminar el plato '{name}'?\n\n⚠️ Se eliminarán también sus ingredientes asociados.",
        "Confirmar eliminación",
        parent=app.root
    )
    if confirm == "Cancel":
        return
    try:
        app.dish_model.delete_from_id(dish_id)
        load_dishes(app)
        ttk.dialogs.Messagebox.show_info("Plato eliminado", "Éxito")
    except Exception as e:
        logger.error(f"Error al eliminar plato: {e}")
        ttk.dialogs.Messagebox.show_error("No se pudo eliminar el plato", "Error")


def view_dish_ingredients(app):
    dish = get_selected_dish(app)
    if not dish:
        return
    dish_id, name, price = dish
    ingredients = app.dish_model.get_ingredients_for_dish(dish_id)

    win = ttk.Toplevel(title=f"👁️ Ingredientes de: {name}")
    win.geometry("400x300")
    win.transient(app.root)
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


def load_dishes(app):
    for item in app.tree_dishes.get_children():
        app.tree_dishes.delete(item)
    dishes = app.dish_model.get_all_dishes()
    for row in dishes:
        app.tree_dishes.insert("", "end", values=(row[1], f"${row[2]:.2f}"))


def add_dish_window(app):
    win = ttk.Toplevel(title="➕ Agregar Plato")
    win.geometry("400x300")
    win.resizable(False, False)
    win.transient(app.root)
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

            dish_id = app.dish_model.add_dish(name, price)
            if dish_id:
                open_ingredients_window(app, dish_id, name)
                win.destroy()
                load_dishes(app)
            else:
                ttk.dialogs.Messagebox.show_error("Error al crear plato", "Error")

        except ValueError:
            ttk.dialogs.Messagebox.show_error("Precio inválido", "Error")

    btn_frame = ttk.Frame(main_frame)
    btn_frame.pack(pady=20)
    ttk.Button(btn_frame, text="💾 Crear Plato", command=save_dish, style="Success.TButton", width=15).pack(side="left", padx=5)
    ttk.Button(btn_frame, text="Cancelar", command=win.destroy, style="Outline.Secondary.TButton", width=15).pack(side="left", padx=5)

    name_input.focus()


def open_ingredients_window(app, dish_id, dish_name):
    win = ttk.Toplevel(title=f"🧂 Ingredientes para: {dish_name}")
    win.geometry("500x400")
    win.transient(app.root)
    win.grab_set()

    card = Card(win, f"Agrega insumos para '{dish_name}'")

    products = app.product_model.get_all()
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
                        app.dish_model.add_ingredient_to_dish(dish_id, product_id, qty_needed)
                except ValueError:
                    pass

        ttk.dialogs.Messagebox.show_info("Ingredientes guardados", "Éxito")
        win.destroy()

    ttk.Button(card, text="💾 Guardar Ingredientes", command=save_ingredients, style="Success.TButton").pack(pady=10)
    ttk.Button(card, text="Cerrar", command=win.destroy, style="Secondary.TButton").pack()
