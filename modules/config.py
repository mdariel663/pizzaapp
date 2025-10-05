import os

def get_db_path():
    if os.name == "nt":  # Windows
        app_data = os.environ["AppData"]
        return os.path.join(app_data, "pizzeria.db")
    else:  # Linux/Mac
        return "pizzeria.db"
