import ttkbootstrap as ttk
from components.cards import Card
from components.buttons import ModernButton, DangerButton

from . import products as products_view
from . import reports as reports_view


def show_admin(app):
    app.clear_window()
    card = Card(app.root, "👑 Panel de Administrador")

    ModernButton(card, "📦 Productos", lambda: products_view.show_products_and_dishes(app))
    ModernButton(card, "📈 Reportes de Ganancias", lambda: reports_view.show_reports(app))
    DangerButton(card, "🚪 Cerrar sesión", app.login_window)
