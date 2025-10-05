from sqlite3 import IntegrityError
from tkinter import messagebox

class User:
    def __init__(self, db):
        self.db = db
        self.role = None
        self.db.cur.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE,
                password TEXT,
                role TEXT
            )
        """)
        db.conn.commit()
        self.create("admin", "admin", "admin")
        self.create("empleado", "1234", "empleado")

    def check_login(self, user, pw):
        self.db.cur.execute("SELECT role FROM users WHERE username=? AND password=?", (user, pw))
        result = self.db.cur.fetchone()
        if result:
            self.role = result[0]
            return True
        else:
            messagebox.showerror("Error", "Usuario o contraseña incorrectos")
            return False

    def create(self, user: str, password: str, role: str):
        try:
            self.db.cur.execute("INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
                                (user, password, role))
            self.db.conn.commit()
        except IntegrityError:
            pass
