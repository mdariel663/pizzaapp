from utils.logger import logger

class Dish:
    def __init__(self, db):
        self.db = db
        self.db.cur.execute("""
            CREATE TABLE IF NOT EXISTS dishes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                sale_price REAL NOT NULL
            )
        """)
        self.db.cur.execute("""
            CREATE TABLE IF NOT EXISTS dish_ingredients (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                dish_id INTEGER NOT NULL,
                product_id INTEGER NOT NULL,
                quantity_needed REAL NOT NULL,
                FOREIGN KEY(dish_id) REFERENCES dishes(id) ON DELETE CASCADE,
                FOREIGN KEY(product_id) REFERENCES products(id) ON DELETE CASCADE,
                UNIQUE(dish_id, product_id)
            )
        """)
        self.db.conn.commit()
        logger.info("Tablas 'dishes' y 'dish_ingredients' creadas/verificadas")
    
    
    def delete_from_id(self, dish_id):
        # Gracias a ON DELETE CASCADE, los ingredientes se borran solos
        self.db.cur.execute("DELETE FROM dishes WHERE id = ?", (dish_id,))
        self.db.conn.commit()
    
    def update_dish(self, name, price, dish_id):
        self.db.cur.execute(
                    "UPDATE dishes SET name = ?, sale_price = ? WHERE id = ?",
                    (name, price, dish_id)
                )
        self.db.conn.commit()

    def get_dish_by_name(self, name):
        self.db.cur.execute("SELECT id, name, sale_price FROM dishes WHERE name = ?", (name,))
        return self.db.cur.fetchone()
    def add_dish(self, name, sale_price):
        try:
            self.db.cur.execute("INSERT INTO dishes (name, sale_price) VALUES (?, ?)", (name, sale_price))
            self.db.conn.commit()
            dish_id = self.db.cur.lastrowid
            logger.info(f"Plato agregado: {name} (${sale_price}) con ID {dish_id}")
            return dish_id
        except Exception as e:
            logger.error(f"Error al agregar plato {name}: {e}")
            return None

    def add_ingredient_to_dish(self, dish_id, product_id, quantity_needed):
        try:
            self.db.cur.execute(
                "INSERT INTO dish_ingredients (dish_id, product_id, quantity_needed) VALUES (?, ?, ?)",
                (dish_id, product_id, quantity_needed)
            )
            self.db.conn.commit()
            logger.info(f"Insumo ID {product_id} agregado al plato ID {dish_id} (cantidad: {quantity_needed})")
            return True
        except Exception as e:
            logger.error(f"Error al agregar insumo al plato: {e}")
            return False

    def get_all_dishes(self):
        self.db.cur.execute("SELECT id, name, sale_price FROM dishes")
        return self.db.cur.fetchall()

    def get_ingredients_for_dish(self, dish_id):
        self.db.cur.execute("""
            SELECT p.id, p.name, di.quantity_needed, COALESCE(u.name, 'unidad') as unit, p.quantity
            FROM dish_ingredients di
            JOIN products p ON di.product_id = p.id
            LEFT JOIN units u ON p.unit_id = u.id
            WHERE di.dish_id = ?
        """, (dish_id,))
        return self.db.cur.fetchall()

    def get_dish_by_id(self, dish_id):
        self.db.cur.execute("SELECT id, name, sale_price FROM dishes WHERE id = ?", (dish_id,))
        return self.db.cur.fetchone()
