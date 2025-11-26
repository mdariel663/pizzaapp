import ttkbootstrap as ttk
from components.cards import Card
from components.inputs import LabeledEntry
from components.buttons import ModernButton
from utils.logger import logger


def show_login(app):
    app.clear_window()
    card = Card(app.root, "🔐 Iniciar Sesión")

    username_input = LabeledEntry(card, "Usuario")
    password_input = LabeledEntry(card, "Contraseña", show="*")

    def check_login():
        username = username_input.get()
        password = password_input.get()

        if not username or not password:
            ttk.dialogs.Messagebox.show_error("Usuario y contraseña requeridos", "Error")
            return

        if app.user_model.check_login(username, password):
            logger.info("Usuario '%s' logueado correctamente como '%s'", username, app.user_model.role)
            if app.user_model.role == "admin":
                app.admin_window()
            else:
                app.employee_window()
        else:
            logger.warning(f"Intento de login fallido para usuario: {username}")
            ttk.dialogs.Messagebox.show_error("Credenciales incorrectas", "Error")

    ModernButton(card, "Ingresar", check_login, style="Success.TButton")
    username_input.focus()
