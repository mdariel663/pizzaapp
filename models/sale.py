from utils.logger import logger

class Sale:
    def __init__(self, db, product_model):
        self.db = db
        self.product_model = product_model

        self.db.cur.execute("""
            CREATE TABLE IF NOT EXISTS sales (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                dish_id INTEGER NOT NULL,
                product_id INTEGER DEFAULT NULL,
                dish_name TEXT NOT NULL,
                quantity INTEGER NOT NULL,
                total REAL NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(dish_id) REFERENCES dishes(id)
            )
        """)
        self.db.conn.commit()
        # Add product_id column to existing table if missing (lightweight migration)
        try:
            self.db.cur.execute("PRAGMA table_info(sales)")
            cols = [r[1] for r in self.db.cur.fetchall()]
            if 'product_id' not in cols:
                self.db.cur.execute("ALTER TABLE sales ADD COLUMN product_id INTEGER DEFAULT NULL")
                self.db.conn.commit()
        except Exception:
            pass
        logger.info("Tabla 'sales' creada/verificada")

    def register(self, item_id, item_name, quantity, total, ingredients_used, is_product=False):
        try:
            # Iniciar transacción
            self.db.conn.execute("BEGIN")

            # Registrar la venta
            if is_product:
                # For product sales, keep dish_id as 0 (table requires non-null) and store product_id
                self.db.cur.execute(
                    "INSERT INTO sales (dish_id, product_id, dish_name, quantity, total) VALUES (?, ?, ?, ?, ?)",
                    (0, item_id, item_name, quantity, total)
                )
            else:
                self.db.cur.execute(
                    "INSERT INTO sales (dish_id, dish_name, quantity, total) VALUES (?, ?, ?, ?)",
                    (item_id, item_name, quantity, total)
                )

            # Para cada ingrediente, obtener stock ACTUAL y descontar
            for product_id, qty_needed_per_unit in ingredients_used:
                # Obtener stock ACTUAL desde la base de datos (no de caché)
                self.db.cur.execute("SELECT quantity FROM products WHERE id = ?", (product_id,))
                result = self.db.cur.fetchone()
                if result is None:
                    raise ValueError(f"Insumo ID {product_id} no encontrado")
                
                current_stock = result[0]
                required = qty_needed_per_unit * quantity

                if current_stock < required:
                    raise ValueError(f"Stock insuficiente para insumo ID {product_id}")

                new_stock = current_stock - required
                self.db.cur.execute("UPDATE products SET quantity = ? WHERE id = ?", (new_stock, product_id))
                logger.info(f"Insumo ID {product_id}: {current_stock} → {new_stock}")

            # Confirmar transacción
            self.db.conn.commit()
            logger.info(f"Venta registrada: {quantity}x {item_name} = ${total:.2f}")
            return True

        except Exception as e:
            self.db.conn.rollback()
            logger.error(f"Error al registrar venta: {e}")
            return False
