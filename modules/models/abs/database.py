import sqlite3

class Database:
    def __init__(self, db_path):
        # Use a reasonable timeout and allow cross-thread usage. Also enable
        # WAL journal mode and a busy timeout to reduce "database is locked"
        # errors when multiple cursors/operations happen in short succession.
        self.conn = sqlite3.connect(db_path, check_same_thread=False, timeout=5.0)
        # Set a busy timeout (in milliseconds) to let SQLite wait for locks
        try:
            self.conn.execute("PRAGMA busy_timeout = 5000")
            # Prefer WAL mode for better concurrency (multiple readers + one writer)
            self.conn.execute("PRAGMA journal_mode = WAL")
        except Exception:
            # If pragmas are not supported for any reason, continue without failing
            pass
        self.cur = self.conn.cursor()
