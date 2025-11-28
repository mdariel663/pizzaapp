import ttkbootstrap as ttk
from typing import Optional, Callable


class LabeledEntry(ttk.Frame):
    """Modern input field with label."""
    
    def __init__(
        self,
        parent,
        label_text: str,
        show: Optional[str] = None,
        initial_value: str = "",
        placeholder: Optional[str] = None,
        readonly: bool = False,
        required: bool = False,
        **kwargs
    ):
        """
        Create a labeled entry widget.
        
        Args:
            parent: Parent widget
            label_text: Label text
            show: Character to show instead of typing (e.g., "*" for password)
            initial_value: Initial entry value
            placeholder: Placeholder text
            readonly: Make entry read-only
            required: Mark as required in label
        """
        super().__init__(parent, **kwargs)
        self.pack(fill="x", pady=8, padx=2)
        
        # Label with required indicator
        label_frame = ttk.Frame(self)
        label_frame.pack(anchor="w", fill="x")
        
        required_text = " *" if required else ""
        label = ttk.Label(
            label_frame,
            text=f"{label_text}{required_text}",
            font=("TkDefaultFont", 10)
        )
        label.pack(side="left", anchor="w")
        
        # Entry widget
        self.entry = ttk.Entry(self, show=show)
        self.entry.pack(fill="x", pady=(6, 0), ipady=6)
        
        # Set initial value if provided
        if initial_value:
            self.entry.insert(0, initial_value)
        
        # Add placeholder if provided
        if placeholder:
            self._setup_placeholder(placeholder)
        
        # Make read-only if specified
        if readonly:
            self.entry.configure(state="readonly")
    
    def _setup_placeholder(self, placeholder: str):
        """Setup placeholder text functionality."""
        self.placeholder = placeholder
        self.entry.bind("<FocusIn>", self._on_focus_in)
        self.entry.bind("<FocusOut>", self._on_focus_out)
        
        if not self.entry.get():
            self.entry.insert(0, placeholder)
            self.entry.configure(foreground="gray")
    
    def _on_focus_in(self, event):
        """Clear placeholder on focus."""
        if self.entry.get() == self.placeholder:
            self.entry.delete(0, "end")
            self.entry.configure(foreground="black")
    
    def _on_focus_out(self, event):
        """Show placeholder if empty."""
        if not self.entry.get():
            self.entry.insert(0, self.placeholder)
            self.entry.configure(foreground="gray")
    
    def get(self) -> str:
        """Get entry value."""
        val = self.entry.get()
        # Return empty if it's the placeholder
        if hasattr(self, 'placeholder') and val == self.placeholder:
            return ""
        return val
    
    def set(self, value: str):
        """Set entry value."""
        self.entry.delete(0, "end")
        self.entry.insert(0, value)
    
    def focus(self):
        """Set focus to entry."""
        self.entry.focus()
    
    def clear(self):
        """Clear entry value."""
        self.entry.delete(0, "end")


class PasswordEntry(LabeledEntry):
    """Password entry field with optional show/hide toggle."""
    
    def __init__(
        self,
        parent,
        label_text: str = "Contraseña",
        show_toggle: bool = True,
        **kwargs
    ):
        super().__init__(parent, label_text, show="•", **kwargs)
        self.show_toggle = show_toggle
        self.is_showing = False
        
        if show_toggle:
            self._create_toggle()
    
    def _create_toggle(self):
        """Create show/hide password toggle button."""
        toggle_frame = ttk.Frame(self)
        toggle_frame.pack(fill="x", pady=(4, 0))
        
        def toggle_password():
            self.is_showing = not self.is_showing
            show_char = "" if self.is_showing else "•"
            self.entry.configure(show=show_char)
            toggle_btn.configure(text="👁️ Ocultar" if self.is_showing else "👁️ Mostrar")
        
        toggle_btn = ttk.Button(
            toggle_frame,
            text="👁️ Mostrar",
            command=toggle_password,
            width=15
        )
        toggle_btn.pack(anchor="e")


class NumericEntry(LabeledEntry):
    """Entry field that only accepts numeric input."""
    
    def __init__(
        self,
        parent,
        label_text: str,
        allow_decimal: bool = True,
        min_value: Optional[float] = None,
        max_value: Optional[float] = None,
        **kwargs
    ):
        super().__init__(parent, label_text, **kwargs)
        
        self.allow_decimal = allow_decimal
        self.min_value = min_value
        self.max_value = max_value
        
        # Register validation function
        vcmd = (self.register(self._validate), "%S", "%P")
        self.entry.configure(validate="key", validatecommand=vcmd)
    
    def _validate(self, char: str, new_value: str) -> bool:
        """Validate numeric input."""
        if not new_value:
            return True
        
        if not char:
            return True
        
        try:
            if self.allow_decimal:
                float(new_value)
            else:
                int(new_value)
            return True
        except ValueError:
            return False


class ComboboxField(ttk.Frame):
    """Modern combobox with label."""
    
    def __init__(
        self,
        parent,
        label_text: str,
        values: list = None,
        initial_value: str = "",
        readonly: bool = True,
        **kwargs
    ):
        super().__init__(parent, **kwargs)
        self.pack(fill="x", pady=8, padx=2)
        
        # Label
        label = ttk.Label(self, text=label_text, font=("TkDefaultFont", 10))
        label.pack(anchor="w")
        
        # Combobox
        self.var = ttk.StringVar(value=initial_value)
        self.combobox = ttk.Combobox(
            self,
            textvariable=self.var,
            values=values or [],
            state="readonly" if readonly else "normal"
        )
        self.combobox.pack(fill="x", pady=(6, 0), ipady=6)
    
    def get(self) -> str:
        """Get selected value."""
        return self.var.get()
    
    def set(self, value: str):
        """Set selected value."""
        self.var.set(value)
    
    def set_values(self, values: list):
        """Update available values."""
        self.combobox.configure(values=values)
