import ttkbootstrap as ttk

class LabeledEntry(ttk.Frame):
    def __init__(self, parent, label_text, show=None, initial_value=""):
        super().__init__(parent)
        self.pack(fill="x", pady=2)

        ttk.Label(self, text=label_text).pack(anchor="w")
        self.entry = ttk.Entry(self, show=show)
        self.entry.pack(fill="x", pady=(2, 0))
        if initial_value:
            self.entry.insert(0, initial_value)

    def get(self):
        return self.entry.get()

    def focus(self):
        self.entry.focus()
