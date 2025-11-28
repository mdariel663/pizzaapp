from sqlite3 import IntegrityError, OperationalError
import time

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
            return False

    def get_role(self, username: str):
        """Return role for given username or None if not found."""
        try:
            self.db.cur.execute("SELECT role FROM users WHERE username=?", (username,))
            res = self.db.cur.fetchone()
            return res[0] if res else None
        except Exception:
            return None

    def create(self, user: str, password: str, role: str):
        # Try a few times if the database is temporarily locked.
        attempts = 3
        for attempt in range(attempts):
            try:
                self.db.cur.execute("INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
                                    (user, password, role))
                self.db.conn.commit()
                break
            except IntegrityError:
                # already exists, nothing to do
                break
            except OperationalError as e:
                # sqlite 'database is locked' can happen transiently; retry a bit
                if 'database is locked' in str(e).lower() and attempt + 1 < attempts:
                    time.sleep(0.1 * (attempt + 1))
                    continue
                else:
                    # re-raise other operational errors or when out of retries
                    raise
