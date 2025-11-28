from utils.logger import logger


class Unit:
    def __init__(self, db):
        self.db = db
        self.db.cur.execute(
            """
            CREATE TABLE IF NOT EXISTS units (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                active INTEGER NOT NULL DEFAULT 1
            )
            """
        )
        self.db.conn.commit()

        # Seed common units if table is empty
        try:
            self.db.cur.execute("SELECT COUNT(1) FROM units")
            count = self.db.cur.fetchone()[0]
            if count == 0:
                defaults = ["kg", "g", "L", "ml", "unidad", "pz"]
                for u in defaults:
                    try:
                        self.add(u, active=1)
                    except Exception:
                        pass
            logger.info("Tabla 'units' creada/verificada y semillas aplicadas si era necesario")
        except Exception:
            logger.error("Error verificando/sembrando tabla 'units'")

    def add(self, name, active=1):
        try:
            self.db.cur.execute(
                "INSERT INTO units (name, active) VALUES (?, ?)",
                (name, int(bool(active)))
            )
            self.db.conn.commit()
            return self.db.cur.lastrowid
        except Exception as e:
            logger.error(f"Error al agregar unidad {name}: {e}")
            return None

    def get_all(self):
        self.db.cur.execute("SELECT id, name, active FROM units ORDER BY name")
        return self.db.cur.fetchall()

    def get_active_unit_names(self):
        self.db.cur.execute("SELECT name FROM units WHERE active = 1 ORDER BY name")
        return [r[0] for r in self.db.cur.fetchall()]

    def set_active(self, unit_name, active=1):
        try:
            self.db.cur.execute("UPDATE units SET active = ? WHERE name = ?", (int(bool(active)), unit_name))
            self.db.conn.commit()
            return True
        except Exception as e:
            logger.error(f"Error cambiando estado de unidad {unit_name}: {e}")
            return False
