import ttkbootstrap as ttk
from ttkbootstrap.constants import *

class ModernButton(ttk.Button):
    def __init__(self, parent, text, command=None, style="Primary.TButton", **kwargs):
        super().__init__(parent, text=text, command=command, style=style, **kwargs)
        self.pack(pady=5, padx=10, fill="x")

class BackButton(ttk.Button):
    def __init__(self, parent, command, text="Volver", **kwargs):
        super().__init__(parent, text=text, command=command, style="Outline.Secondary.TButton", width=15, **kwargs)
        self.pack(pady=10)

class DangerButton(ttk.Button):
    def __init__(self, parent, text, command=None, **kwargs):
        super().__init__(parent, text=text, command=command, style="Danger.TButton", **kwargs)
        self.pack(pady=5, padx=10, fill="x")
