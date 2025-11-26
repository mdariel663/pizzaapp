import ttkbootstrap as ttk
from components.cards import Card
from components.inputs import LabeledEntry
from components.buttons import ModernButton, BackButton

from utils.logger import logger


def show_sales(app):
    app.clear_window()
    card = Card(app.root, "💵 Registrar Venta de Plato")

    dishes = app.dish_model.get_all_dishes()
    if not dishes:
        ttk.dialogs.Messagebox.show_warning("No hay platos creados", "Advertencia")
        app.employee_window()
        return

    dish_names = [f"{d[1]} - ${d[2]:.2f}" for d in dishes]
    products = app.product_model.get_all()
    sellable_products = [p for p in products if len(p) > 5 and p[5]]
    product_names = [f"{p[1]} - ${p[4]:.2f}" for p in sellable_products]

    sell_type = ttk.StringVar(value="dish")
    frame_type = ttk.Frame(card)
    frame_type.pack(fill="x", padx=10, pady=(10, 0))
    ttk.Radiobutton(frame_type, text="Plato", variable=sell_type, value="dish").pack(side="left", padx=5)
    ttk.Radiobutton(frame_type, text="Insumo (vendible)", variable=sell_type, value="product").pack(side="left", padx=5)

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

    def _get_index_in_list(text, lst):
        try:
            for i, v in enumerate(lst):
                if v == text:
                    return i
            return -1
        except Exception:
            return -1

    def register_sale():
        try:
            qty = int(qty_input.get())
            if qty <= 0:
                ttk.dialogs.Messagebox.show_warning("Cantidad debe ser mayor a 0", "Advertencia")
                return

            if sell_type.get() == 'dish':
                selected_idx = _get_index_in_list(selection_var.get(), dish_names)
                if selected_idx == -1:
                    ttk.dialogs.Messagebox.show_warning("Selecciona un plato", "Advertencia")
                    return
                dish_id, dish_name, sale_price = dishes[selected_idx]

                ingredients = app.dish_model.get_ingredients_for_dish(dish_id)
                for prod_id, prod_name, qty_needed, unit, current_stock in ingredients:
                    required = qty_needed * qty
                    if current_stock < required:
                        ttk.dialogs.Messagebox.show_error(f"Stock insuficiente de '{prod_name}'\nNecesitas {required} {unit}, tienes {current_stock}", "Error")
                        return

                total = qty * sale_price
                ingredients_used = [(prod_id, qty_needed) for prod_id, _, qty_needed, _, _ in ingredients]

                if app.sale_model.register(dish_id, dish_name, qty, total, ingredients_used, is_product=False):
                    ttk.dialogs.Messagebox.show_info(f"Venta exitosa\nTotal: ${total:.2f}", "Éxito")
                    app.employee_window()
                else:
                    ttk.dialogs.Messagebox.show_error("Error al registrar venta", "Error")
            else:
                selected_idx = _get_index_in_list(selection_var.get(), product_names)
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

                if app.sale_model.register(prod_id, prod_name, qty, total, ingredients_used, is_product=True):
                    ttk.dialogs.Messagebox.show_info(f"Venta exitosa\nTotal: ${total:.2f}", "Éxito")
                    app.employee_window()
                else:
                    ttk.dialogs.Messagebox.show_error("Error al registrar venta", "Error")

        except ValueError:
            ttk.dialogs.Messagebox.show_error("Cantidad inválida", "Error")
        except Exception as e:
            logger.error(f"Error inesperado: {e}")
            ttk.dialogs.Messagebox.show_error("Error inesperado", "Error")

    ModernButton(card, "✅ Registrar Venta", register_sale, style="Success.TButton")
    BackButton(card, app.employee_window)
