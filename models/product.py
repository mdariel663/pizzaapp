from utils.logger import logger

class Product:
    def __init__(self, db):
        self.db = db
        self.db.cur.execute("""
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                quantity REAL NOT NULL DEFAULT 0,
                unit TEXT DEFAULT 'unidad',
                cost_per_unit REAL NOT NULL,
                sellable INTEGER NOT NULL DEFAULT 0
            )
        """)
        self.db.conn.commit()
        # Ensure compatibility with older DBs: add 'sellable' column if missing
        try:
            self.db.cur.execute("PRAGMA table_info(products)")
            cols = [r[1] for r in self.db.cur.fetchall()]
            if 'sellable' not in cols:
                self.db.cur.execute("ALTER TABLE products ADD COLUMN sellable INTEGER NOT NULL DEFAULT 0")
                self.db.conn.commit()
        except Exception:
            # If the ALTER fails for any reason, ignore to keep app usable
            pass
        logger.info("Tabla 'products' (insumos) creada/verificada")

    def add(self, name, quantity, unit, cost_per_unit, sellable=0):
        try:
            self.db.cur.execute(
                "INSERT INTO products (name, quantity, unit, cost_per_unit, sellable) VALUES (?, ?, ?, ?, ?)",
                (name, quantity, unit, cost_per_unit, int(bool(sellable)))
            )
            self.db.conn.commit()
            logger.info(f"Insumo agregado: {name} ({quantity} {unit})")
            return self.db.cur.lastrowid
        except Exception as e:
            logger.error(f"Error al agregar insumo {name}: {e}")
            return None

    def get_all(self):
        self.db.cur.execute("SELECT id, name, quantity, unit, cost_per_unit, sellable FROM products")
        return self.db.cur.fetchall()

    def get_by_name(self, name):
        self.db.cur.execute(
            "SELECT id, name, quantity, unit, cost_per_unit, sellable FROM products WHERE name = ?",
            (name,)
        )
        return self.db.cur.fetchone()

    def update_product(self, product_id, name, quantity, unit, cost_per_unit, sellable=0):
        try:
            self.db.cur.execute(
                "UPDATE products SET name = ?, quantity = ?, unit = ?, cost_per_unit = ?, sellable = ? WHERE id = ?",
                (name, quantity, unit, cost_per_unit, int(bool(sellable)), product_id)
            )
            self.db.conn.commit()
            logger.info(f"Insumo actualizado ID {product_id}: {name}")
            return True
        except Exception as e:
            logger.error(f"Error al actualizar insumo ID {product_id}: {e}")
            return False

    def delete_from_id(self, product_id):
        try:
            self.db.cur.execute("DELETE FROM products WHERE id = ?", (product_id,))
            self.db.conn.commit()
            logger.info(f"Insumo eliminado ID {product_id}")
            return True
        except Exception as e:
            logger.error(f"Error al eliminar insumo ID {product_id}: {e}")
            return False

    def update_stock(self, product_id, new_quantity):
        self.db.cur.execute("UPDATE products SET quantity = ? WHERE id = ?", (new_quantity, product_id))
        self.db.conn.commit()
        logger.info(f"Stock actualizado para insumo ID {product_id}: {new_quantity}")

    def get_by_id(self, product_id):
        self.db.cur.execute("SELECT id, name, quantity, unit, cost_per_unit, sellable FROM products WHERE id = ?", (product_id,))
        return self.db.cur.fetchone()  # (id, name, quantity, unit, cost, sellable)
