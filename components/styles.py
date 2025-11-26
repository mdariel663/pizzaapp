import ttkbootstrap as ttk

def apply_styles(root):
    # Create the Style using the application's root as master and then set the
    # theme with `theme_use`. This avoids certain internal initialization
    # paths that can trigger crashes in some environments when the theme is
    # passed directly to the constructor.
    try:
        style = ttk.Style(root)
        style.theme_use('cosmo')

        style.configure("Primary.TButton", padding=8)
        style.configure("Danger.TButton", padding=8)
        style.configure("Success.TButton", padding=8)
        style.configure("Card.TFrame", background="#f8f9fa", relief="raised", borderwidth=1)
        style.configure("Header.TLabel", foreground="#333")
    except Exception:
        # If style/theme initialization fails for any reason, fall back to
        # doing nothing to avoid crashing the whole app; widgets will still
        # be created with default styling.
        return
