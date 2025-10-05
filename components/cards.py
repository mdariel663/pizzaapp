import ttkbootstrap as ttk

class Card(ttk.Frame):
    def __init__(self, parent, title="", padding=15, **kwargs):
        super().__init__(parent, style="Card.TFrame", padding=padding, **kwargs)
        self.pack(fill="both", expand=True, padx=10, pady=10)

        if title:
            title_label = ttk.Label(self, text=title, style="Header.TLabel")
            title_label.pack(pady=(0, 10))
