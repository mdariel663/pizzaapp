import sqlite3

# class DatabaseManager:
#     def __init__(self, db_path):
#         # Use a reasonable timeout and allow cross-thread usage. Also enable
#         # WAL journal mode and a busy timeout to reduce "DatabaseManager is locked"
#         # errors when multiple cursors/operations happen in short succession.
#         self.conn = sqlite3.connect(db_path, check_same_thread=False, timeout=5.0)
#         # Set a busy timeout (in milliseconds) to let SQLite wait for locks
#         try:
#             self.conn.execute("PRAGMA busy_timeout = 5000")
#             # Prefer WAL mode for better concurrency (multiple readers + one writer)
#             self.conn.execute("PRAGMA journal_mode = WAL")
#         except Exception:
#             # If pragmas are not supported for any reason, continue without failing
#             pass
#         self.cur = self.conn.cursor()
# db_manager.py
import threading
import queue
import time
from typing import Any, Callable, List, Optional, Tuple

class DatabaseManager:
    def __init__(self, db_path: str, timeout: float = 10.0):
        self.db_path = db_path
        self.timeout = timeout
        self._queue: queue.Queue = queue.Queue()
        self._results: dict[int, Any] = {}
        self._result_ready: dict[int, threading.Event] = {}
        self._counter = 0
        self._lock = threading.Lock()

        # Start the dedicated DB thread
        self._db_thread = threading.Thread(target=self._db_worker, daemon=True)
        self._db_thread.start()

    def _db_worker(self):
        # Open connection in the worker thread (SQLite connections are thread-local)
        conn = sqlite3.connect(self.db_path, timeout=self.timeout, isolation_level=None)
        conn.execute("PRAGMA journal_mode=WAL;")  # Better concurrency
        try:
            while True:
                task_id, func = self._queue.get()
                if task_id is None:
                    break  # shutdown signal
                try:
                    result = func(conn)
                    self._results[task_id] = result
                except Exception as e:
                    self._results[task_id] = e
                finally:
                    self._result_ready[task_id].set()
                    self._queue.task_done()
        finally:
            conn.close()

    def _submit(self, func: Callable[[sqlite3.Connection], Any]) -> Any:
        with self._lock:
            task_id = self._counter
            self._counter += 1

        event = threading.Event()
        self._result_ready[task_id] = event
        self._queue.put((task_id, func))

        # Wait for result (or exception)
        event.wait()
        result = self._results.pop(task_id)
        self._result_ready.pop(task_id)

        if isinstance(result, Exception):
            raise result
        return result
    
    def execute(self, sql: str, params: tuple = ()) -> None:
            def _run(conn: sqlite3.Connection):
             with conn:  # starts transaction
                 cursor = conn.cursor()
                 cursor.execute(sql, params)
                 return cursor.lastrowid
            return
    
    def executescript(self, script: str) -> None:
        def _run(conn: sqlite3.Connection):
            conn.executescript(script)
            conn.commit()
        self._submit(_run)

    def fetchone(self, sql: str, params: Tuple = ()) -> Optional[Tuple]:
        def _run(conn: sqlite3.Connection):
            cursor = conn.cursor()
            cursor.execute(sql, params)
            row = cursor.fetchone()
            cursor.close()
            return row
        return self._submit(_run)

    def fetchall(self, sql: str, params: Tuple = ()) -> List[Tuple]:
        def _run(conn: sqlite3.Connection):
            cursor = conn.cursor()
            cursor.execute(sql, params)
            rows = cursor.fetchall()
            cursor.close()
            return rows
        return self._submit(_run)