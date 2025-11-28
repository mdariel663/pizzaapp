import ttkbootstrap as ttk


def apply_styles(root):
    """Apply professional modern styling to the application."""
    try:
        style = ttk.Style()
        
        # Button styling
        style.configure(
            "TButton",
            padding=10,
            font=("TkDefaultFont", 10),
            relief="raised",
            borderwidth=1
        )
        
        # Primary button
        style.configure(
            "info.TButton",
            font=("TkDefaultFont", 10, "bold"),
            padding=12
        )
        
        # Success button
        style.configure(
            "success.TButton",
            font=("TkDefaultFont", 10, "bold"),
            padding=12
        )
        
        # Danger button
        style.configure(
            "danger.TButton",
            font=("TkDefaultFont", 10, "bold"),
            padding=12
        )
        
        # Card frame with modern appearance
        style.configure(
            "Card.TFrame",
            background="#f8f9fa",
            relief="raised",
            borderwidth=1,
            padding=15
        )
        
        # Header label styling
        style.configure(
            "Header.TLabel",
            font=("TkDefaultFont", 14, "bold"),
            foreground="#2c3e50",
            background="#f8f9fa"
        )
        
        # Subtitle label
        style.configure(
            "Subtitle.TLabel",
            font=("TkDefaultFont", 11),
            foreground="#555",
            background="#f8f9fa"
        )
        
        # Regular label
        style.configure(
            "TLabel",
            font=("TkDefaultFont", 10),
            background="white"
        )
        
        # Entry field styling
        style.configure(
            "TEntry",
            padding=8,
            font=("TkDefaultFont", 10),
            relief="solid",
            borderwidth=1
        )
        
        # Frame styling
        style.configure(
            "TFrame",
            background="white",
            relief="flat"
        )
        
        # Treeview styling
        style.configure(
            "Treeview",
            rowheight=25,
            font=("TkDefaultFont", 9),
            fieldbackground="white",
            background="white"
        )
        
        style.configure(
            "Treeview.Heading",
            font=("TkDefaultFont", 10, "bold"),
            relief="raised",
            padding=10
        )
        
        # Notebook (tabs) styling
        style.configure(
            "TNotebook",
            background="white",
            borderwidth=0
        )
        
        style.configure(
            "TNotebook.Tab",
            padding=12,
            font=("TkDefaultFont", 10)
        )
        
        # Scrollbar styling
        style.configure(
            "Vertical.TScrollbar",
            background="#ecf0f1",
            troughcolor="#ecf0f1",
            borderwidth=0,
            arrowcolor="#34495e",
            darkcolor="#bdc3c7",
            lightcolor="#ecf0f1"
        )
        
    except Exception as e:
        # Fail silently if style configuration errors occur
        # Widgets will use defaults
        from utils.logger import logger
        logger.debug(f"Style configuration warning: {e}")
        return
