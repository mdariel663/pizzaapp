import ttkbootstrap as ttk
from typing import Optional


class Card(ttk.Frame):
    """Modern card component with title and professional styling."""
    
    def __init__(
        self,
        parent,
        title: str = "",
        padding: int = 20,
        relief: str = "raised",
        borderwidth: int = 1,
        bg_color: Optional[str] = None,
        **kwargs
    ):
        """
        Create a modern card.
        
        Args:
            parent: Parent widget
            title: Card title text
            padding: Internal padding
            relief: Border relief style (raised, sunken, flat, ridge, groove, solid)
            borderwidth: Border width in pixels
            bg_color: Background color (uses theme default if None)
        """
        super().__init__(
            parent,
            relief=relief,
            borderwidth=borderwidth,
            padding=padding,
            **kwargs
        )
        self.pack(fill="both", expand=True, padx=12, pady=12)
        
        # Apply title if provided
        if title:
            self._create_title(title)
    
    def _create_title(self, title: str):
        """Create and style the card title."""
        title_frame = ttk.Frame(self)
        title_frame.pack(fill="x", padx=0, pady=(0, 15))
        
        # Title label with emphasis
        title_label = ttk.Label(
            title_frame,
            text=title,
            font=("TkDefaultFont", 14, "bold")
        )
        title_label.pack(anchor="w")
        
        # Separator line under title
        separator = ttk.Frame(title_frame, height=2, relief="sunken", borderwidth=1)
        separator.pack(fill="x", pady=(8, 0))


class InfoCard(ttk.Frame):
    """Information display card."""
    
    def __init__(
        self,
        parent,
        title: str = "",
        content_dict: Optional[dict] = None,
        **kwargs
    ):
        """
        Create an info card showing key-value pairs.
        
        Args:
            parent: Parent widget
            title: Card title
            content_dict: Dictionary of {label: value} pairs
        """
        super().__init__(parent, relief="raised", borderwidth=1, padding=15, **kwargs)
        self.pack(fill="both", expand=True, padx=10, pady=10)
        
        if title:
            title_label = ttk.Label(self, text=title, font=("TkDefaultFont", 12, "bold"))
            title_label.pack(anchor="w", pady=(0, 10))
        
        if content_dict:
            self._populate_content(content_dict)
    
    def _populate_content(self, content_dict: dict):
        """Populate card with content."""
        for label, value in content_dict.items():
            row_frame = ttk.Frame(self)
            row_frame.pack(fill="x", pady=4)
            
            ttk.Label(row_frame, text=f"{label}:", font=("TkDefaultFont", 10, "bold")).pack(
                side="left", anchor="w"
            )
            ttk.Label(row_frame, text=str(value), foreground="#555").pack(
                side="right", anchor="e"
            )
    
    def add_row(self, label: str, value: str):
        """Dynamically add a row to the info card."""
        row_frame = ttk.Frame(self)
        row_frame.pack(fill="x", pady=4)
        
        ttk.Label(row_frame, text=f"{label}:", font=("TkDefaultFont", 10, "bold")).pack(
            side="left", anchor="w"
        )
        ttk.Label(row_frame, text=value, foreground="#555").pack(
            side="right", anchor="e"
        )


class WarningCard(ttk.Frame):
    """Warning/alert card component."""
    
    def __init__(
        self,
        parent,
        message: str = "",
        warning_type: str = "warning",  # warning, error, info, success
        **kwargs
    ):
        """
        Create a warning/alert card.
        
        Args:
            parent: Parent widget
            message: Alert message
            warning_type: Type of alert (affects styling)
        """
        colors = {
            "warning": "#fff3cd",
            "error": "#f8d7da",
            "info": "#d1ecf1",
            "success": "#d4edda"
        }
        text_colors = {
            "warning": "#856404",
            "error": "#721c24",
            "info": "#0c5460",
            "success": "#155724"
        }
        
        super().__init__(
            parent,
            relief="raised",
            borderwidth=1,
            padding=12,
            **kwargs
        )
        self.pack(fill="x", padx=10, pady=10)
        
        # Set background based on type
        style = ttk.Style()
        bg_color = colors.get(warning_type, colors["warning"])
        text_color = text_colors.get(warning_type, text_colors["warning"])
        
        # Message label
        if message:
            msg_label = ttk.Label(
                self,
                text=message,
                wraplength=400,
                foreground=text_color
            )
            msg_label.pack(anchor="w", padx=5, pady=5)
