import ttkbootstrap as ttk

class LabeledEntry:
    def __init__(self, parent, label_text, show=None, **kwargs):
        frame = ttk.Frame(parent)
        frame.pack(fill="x", pady=5, padx=10)

        label = ttk.Label(frame, text=label_text, font=("Helvetica", 10))
        label.pack(anchor="w")

        self.entry = ttk.Entry(frame, show=show, **kwargs)
        self.entry.pack(fill="x", pady=(2, 0))

    def get(self):
        return self.entry.get()

    def focus(self):
        self.entry.focus()
