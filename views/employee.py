import ttkbootstrap as ttk
from components.cards import Card
from components.buttons import ModernButton, DangerButton
from . import sales as sales_view


def show_employee(app):
    app.clear_window()
    card = Card(app.root, "🧑‍🍳 Panel de Empleado")

    ModernButton(card, "💰 Registrar Venta", lambda: sales_view.show_sales(app))
    DangerButton(card, "🚪 Cerrar sesión", app.login_window)
