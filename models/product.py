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
                cost_per_unit REAL NOT NULL
            )
        """)
        self.db.conn.commit()
        logger.info("Tabla 'products' (insumos) creada/verificada")

    def add(self, name, quantity, unit, cost_per_unit):
        try:
            self.db.cur.execute(
                "INSERT INTO products (name, quantity, unit, cost_per_unit) VALUES (?, ?, ?, ?)",
                (name, quantity, unit, cost_per_unit)
            )
            self.db.conn.commit()
            logger.info(f"Insumo agregado: {name} ({quantity} {unit})")
            return self.db.cur.lastrowid
        except Exception as e:
            logger.error(f"Error al agregar insumo {name}: {e}")
            return None

    def get_all(self):
        self.db.cur.execute("SELECT id, name, quantity, unit, cost_per_unit FROM products")
        return self.db.cur.fetchall()

    def update_stock(self, product_id, new_quantity):
        self.db.cur.execute("UPDATE products SET quantity = ? WHERE id = ?", (new_quantity, product_id))
        self.db.conn.commit()
        logger.info(f"Stock actualizado para insumo ID {product_id}: {new_quantity}")

    def get_by_id(self, product_id):
        self.db.cur.execute("SELECT id, name, quantity, unit, cost_per_unit FROM products WHERE id = ?", (product_id,))
        return self.db.cur.fetchone()  # (id, name, quantity, unit, cost)
