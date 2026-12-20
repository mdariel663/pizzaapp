import ttkbootstrap as ttk
from typing import Optional, Callable


class ModernButton(ttk.Button):
    """Modern button with enhanced styling and hover effects."""

    def __init__(
        self,
        parent,
        text: str,
        command: Optional[Callable] = None,
        style: str = "info",
        width: Optional[int] = None,
        icon: str = "",
        tooltip: Optional[str] = None,
        **kwargs,
    ):
        # Enhanced text with optional icon
        display_text = f"{icon} {text}" if icon else text

        # Use ttkbootstrap bootstyles for professional appearance
        super().__init__(
            parent,
            text=display_text,
            command=command,
            bootstyle=style,
            width=width or -1,
            **kwargs,
        )
        self.pack(pady=8, padx=12, fill="x", expand=False)
        self.tooltip = tooltip
        # El tema ttkbootstrap ya aporta el hover por defecto; no se intercambian
        # styles a mano (mezclar style/bootstyle resetea la apariencia y puede
        # lanzar TclError según la versión de ttkbootstrap).


class BackButton(ttk.Button):
    """Navigation button for returning to previous screen."""

    def __init__(self, parent, command: Callable, text: str = "← Volver", **kwargs):
        super().__init__(
            parent,
            text=text,
            command=command,
            bootstyle="secondary-outline",
            width=20,
            **kwargs,
        )
        self.pack(pady=12, padx=12, fill="x", expand=False)
        # Sin cget("bootstyle"): no es una opción Tcl válida y lanza TclError.
        # El hover se mantiene con el estilo del tema.


class DangerButton(ttk.Button):
    """Danger button for destructive operations."""

    def __init__(
        self,
        parent,
        text: str,
        command: Optional[Callable] = None,
        confirm_message: Optional[str] = None,
        **kwargs,
    ):
        super().__init__(
            parent,
            text=f"🗑️ {text}",
            command=self._safe_command(command, confirm_message),
            bootstyle="danger",
            width=-1,
            **kwargs,
        )
        self.pack(pady=8, padx=12, fill="x", expand=False)
        self.confirm_message = confirm_message

    def _safe_command(
        self, command: Callable, confirm_message: Optional[str]
    ) -> Callable:
        """Wrap command with optional confirmation."""
        if not command or not confirm_message:
            return command

        def wrapper():
            import ttkbootstrap as ttk

            result = ttk.dialogs.Messagebox.okcancel(
                confirm_message, "Confirmar acción"
            )
            if result == "OK":
                command()

        return wrapper


class ActionButton(ttk.Button):
    """Generic action button with customizable appearance."""

    def __init__(
        self,
        parent,
        text: str,
        command: Optional[Callable] = None,
        style: str = "success",
        size: str = "medium",
        **kwargs,
    ):
        width_map = {"small": 12, "medium": 20, "large": 30}
        super().__init__(
            parent,
            text=text,
            command=command,
            bootstyle=style,
            width=width_map.get(size, 20),
            **kwargs,
        )
        # Padding based on size
        padding_map = {"small": 4, "medium": 8, "large": 12}
        pady = padding_map.get(size, 8)
        self.pack(pady=pady, padx=12, fill="x", expand=False)
