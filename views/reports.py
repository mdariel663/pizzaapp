import ttkbootstrap as ttk
from components.cards import Card
from components.buttons import BackButton


def show_reports(app):
    app.clear_window()
    card = Card(app.root, "📈 Reporte de Ganancias Reales")

    db = app.db
    db.cur.execute("SELECT SUM(total) FROM sales")
    total_sales = db.cur.fetchone()[0] or 0

    db.cur.execute("""
        SELECT SUM(p.cost_per_unit * di.quantity_needed * s.quantity)
        FROM sales s
        JOIN dish_ingredients di ON s.dish_id = di.dish_id
        JOIN products p ON di.product_id = p.id
        WHERE s.dish_id IS NOT NULL AND s.dish_id != 0
    """)
    total_cost_dishes = db.cur.fetchone()[0] or 0

    db.cur.execute("""
        SELECT SUM(p.cost_per_unit * s.quantity)
        FROM sales s
        JOIN products p ON s.product_id = p.id
        WHERE s.product_id IS NOT NULL
    """)
    total_cost_products = db.cur.fetchone()[0] or 0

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

    # Optional: breakdown per type
    # Dish vs Product totals
    ttk.Label(card, text="\nDetalle:").pack(pady=(10,0))
    detail_frame = ttk.Frame(card)
    detail_frame.pack(fill='both', expand=True, padx=10)

    ttk.Label(detail_frame, text=f"Costo por Platos: ${total_cost_dishes:.2f}").pack(anchor='w')
    ttk.Label(detail_frame, text=f"Costo por Insumos Vendidos: ${total_cost_products:.2f}").pack(anchor='w')

    BackButton(card, app.admin_window)
