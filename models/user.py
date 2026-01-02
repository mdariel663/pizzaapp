# models/user.py
from sqlite3 import IntegrityError
from typing import Optional
import time

from modules.models.abs.database import DatabaseManager



class User:
    def __init__(self, db: DatabaseManager):
        self.db = db
        self.role = None

        # Create table
        self.db.executescript("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE,
                password TEXT,
                role TEXT
            );
        """)

        # Initialize default users
        self._create_safe("admin", "admin", "admin")
        self._create_safe("empleado", "1234", "empleado")

    def _create_safe(self, user: str, password: str, role: str):
        """Helper to avoid retries in main create logic."""
        try:
            self.db.execute(
                "INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
                (user, password, role)
                
            )
        except IntegrityError:
            pass  # already exists

    def check_login(self, username: str, password: str) -> bool:
        result = self.db.fetchone(
            "SELECT role FROM users WHERE username=? AND password=?",
            (username, password)
        )
        if result:
            self.role = result[0]
            return True
        return False

    def get_role(self, username: str) -> Optional[str]:
        result = self.db.fetchone(
            "SELECT role FROM users WHERE username=?",
            (username,)
        )
        print("Result: ", result)
        return result[0] if result else None

    def create(self, user: str, password: str, role: str):
        # No need for retries: the DB manager handles locking internally.
        # But we still catch IntegrityError for UX.
        try:
            self.db.execute(
                "INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
                (user, password, role)
            )
        except IntegrityError:
            pass  # user already exists