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
        **kwargs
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
            **kwargs
        )
        self.pack(pady=8, padx=12, fill="x", expand=False)
        self.tooltip = tooltip
        
        # Bind hover effects (visual feedback)
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
    
    def _on_enter(self, event):
        """Visual feedback on hover."""
        if self.cget("state") != "disabled":
            self.configure(relief="sunken")
    
    def _on_leave(self, event):
        """Reset visual state on leave."""
        self.configure(relief="raised")


class BackButton(ttk.Button):
    """Navigation button for returning to previous screen."""
    def __init__(
        self,
        parent,
        command: Callable,
        text: str = "← Volver",
        **kwargs
    ):
        super().__init__(
            parent,
            text=text,
            command=command,
            bootstyle="secondary-outline",
            width=20,
            **kwargs
        )
        self.pack(pady=12, padx=12, fill="x", expand=False)
        self.bind("<Enter>", lambda e: self.configure(relief="sunken"))
        self.bind("<Leave>", lambda e: self.configure(relief="raised"))


class DangerButton(ttk.Button):
    """Danger button for destructive operations."""
    def __init__(
        self,
        parent,
        text: str,
        command: Optional[Callable] = None,
        confirm_message: Optional[str] = None,
        **kwargs
    ):
        super().__init__(
            parent,
            text=f"🗑️ {text}",
            command=self._safe_command(command, confirm_message),
            bootstyle="danger",
            width=-1,
            **kwargs
        )
        self.pack(pady=8, padx=12, fill="x", expand=False)
        self.confirm_message = confirm_message
    
    def _safe_command(self, command: Callable, confirm_message: Optional[str]) -> Callable:
        """Wrap command with optional confirmation."""
        if not command or not confirm_message:
            return command
        
        def wrapper():
            import ttkbootstrap as ttk
            result = ttk.dialogs.Messagebox.okcancel(
                confirm_message,
                "Confirmar acción"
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
        **kwargs
    ):
        width_map = {"small": 12, "medium": 20, "large": 30}
        super().__init__(
            parent,
            text=text,
            command=command,
            bootstyle=style,
            width=width_map.get(size, 20),
            **kwargs
        )
        # Padding based on size
        padding_map = {"small": 4, "medium": 8, "large": 12}
        pady = padding_map.get(size, 8)
        self.pack(pady=pady, padx=12, fill="x", expand=False)
