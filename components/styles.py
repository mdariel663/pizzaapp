import ttkbootstrap as ttk

def apply_styles(root):
    # The theme should already be set in ttk.Window(themename="cosmo").
    # Here we just configure custom styles that are safe to apply.
    try:
        style = ttk.Style()
        
        # Configure padding for buttons (without using non-existent custom styles)
        style.configure("TButton", padding=8)
        # Configure card background and title label
        style.configure("Card.TFrame", background="#f8f9fa", relief="raised", borderwidth=1)
        style.configure("Header.TLabel", foreground="#333")
    except Exception:
        # If style configuration fails for any reason, fall back to
        # doing nothing to avoid crashing the whole app; widgets will still
        # be created with default styling.
        return
