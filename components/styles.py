import ttkbootstrap as ttk

def apply_styles(root):
    style = ttk.Style("cosmo")
    style.configure("Primary.TButton", font=("Helvetica", 11, "bold"), padding=8)
    style.configure("Danger.TButton", font=("Helvetica", 11), padding=8)
    style.configure("Success.TButton", font=("Helvetica", 11), padding=8)
    style.configure("Card.TFrame", background="#f8f9fa", relief="raised", borderwidth=1)
    style.configure("Header.TLabel", font=("Helvetica", 16, "bold"), foreground="#333")
