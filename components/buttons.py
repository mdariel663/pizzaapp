import ttkbootstrap as ttk
from ttkbootstrap.constants import *

class ModernButton(ttk.Button):
    def __init__(self, parent, text, command=None, style="primary", **kwargs):
        # Use built-in ttkbootstrap styles (primary is safer than Primary.TButton)
        super().__init__(parent, text=text, command=command, bootstyle=style, **kwargs)
        self.pack(pady=5, padx=10, fill="x")

class BackButton(ttk.Button):
    def __init__(self, parent, command, text="Volver", **kwargs):
        # Use secondary for back button
        super().__init__(parent, text=text, command=command, bootstyle="secondary", width=15, **kwargs)
        self.pack(pady=10)

class DangerButton(ttk.Button):
    def __init__(self, parent, text, command=None, **kwargs):
        # Use danger for danger buttons
        super().__init__(parent, text=text, command=command, bootstyle="danger", **kwargs)
        self.pack(pady=5, padx=10, fill="x")
