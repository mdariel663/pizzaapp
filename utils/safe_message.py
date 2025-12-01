
import ttkbootstrap as ttk
import tkinter as _tk
from tkinter import messagebox as _tk_messagebox

# Provide a safe `ttk.dialogs.Messagebox` compatibility wrapper so existing
# `ttk.dialogs.Messagebox.*` calls keep working whether ttkbootstrap's
# dialogs are available or fallback to `tkinter.messagebox`.
try:
    from ttkbootstrap.dialogs import Messagebox as _TBMessagebox

    class _MessageboxWrapper:
        @staticmethod
        def show_error(msg, title="Error", parent=None):
            if hasattr(_TBMessagebox, 'show_error'):
                return _TBMessagebox.show_error(msg, title=title, parent=parent)
            return _tk_messagebox.showerror(title, msg, parent=parent)

        @staticmethod
        def show_info(msg, title="Info", parent=None):
            if hasattr(_TBMessagebox, 'show_info'):
                return _TBMessagebox.show_info(msg, title=title, parent=parent)
            return _tk_messagebox.showinfo(title, msg, parent=parent)

        @staticmethod
        def show_warning(msg, title="Advertencia", parent=None):
            if hasattr(_TBMessagebox, 'show_warning'):
                return _TBMessagebox.show_warning(msg, title=title, parent=parent)
            return _tk_messagebox.showwarning(title, msg, parent=parent)

        @staticmethod
        def show_error_details(msg, title="Error", parent=None):
            if hasattr(_TBMessagebox, 'show_error_details'):
                return _TBMessagebox.show_error_details(msg, title=title, parent=parent)
            return _tk_messagebox.showerror(title, msg, parent=parent)

        @staticmethod
        def okcancel(msg, title="Confirmar", parent=None):
            # ttkbootstrap returns string like 'OK'/'Cancel'; tkinter returns boolean.
            if hasattr(_TBMessagebox, 'okcancel'):
                return _TBMessagebox.okcancel(msg, title=title, parent=parent)
            result = _tk_messagebox.askokcancel(title, msg, parent=parent)
            return "OK" if result else "Cancel"

    ttk.dialogs = type('D', (), {})()
    ttk.dialogs.Messagebox = _MessageboxWrapper
except Exception:
    ttk.dialogs = type('D', (), {})()
    class _MessageboxWrapperFallback:
        @staticmethod
        def show_error(msg, title="Error", parent=None):
            return _tk_messagebox.showerror(title, msg, parent=parent)

        @staticmethod
        def show_info(msg, title="Info", parent=None):
            return _tk_messagebox.showinfo(title, msg, parent=parent)

        @staticmethod
        def show_warning(msg, title="Advertencia", parent=None):
            return _tk_messagebox.showwarning(title, msg, parent=parent)

        @staticmethod
        def okcancel(msg, title="Confirmar", parent=None):
            result = _tk_messagebox.askokcancel(title, msg, parent=parent)
            return "OK" if result else "Cancel"

    ttk.dialogs.Messagebox = _MessageboxWrapperFallback
