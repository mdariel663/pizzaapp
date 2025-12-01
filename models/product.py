from modules.models.abs.database import DatabaseManager
from utils.logger import logger


class Product:
    def __init__(self, db: DatabaseManager):
        self.db = db

        # Ensure legacy products table exists (with textual 'unit') to allow migration
        self.db.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            quantity REAL NOT NULL DEFAULT 0,
            unit TEXT DEFAULT 'unidad',
            cost_per_unit REAL NOT NULL,
            sellable INTEGER NOT NULL DEFAULT 0
        )
        """)
        

        # Ensure 'sellable' column exists (backwards compatibility)
        try:
            cols = [r[1] for r in self.db.fetchall("PRAGMA table_info(products)")]
            if 'sellable' not in cols:
                self.db.execute("ALTER TABLE products ADD COLUMN sellable INTEGER NOT NULL DEFAULT 0")
                
        except Exception:
            pass

        # Automatic migration: convert textual 'unit' -> 'unit_id' FK
        try:
            cols = [r[1] for r in self.db.fetchall("PRAGMA table_info(products)")]
            if 'unit_id' not in cols:
                logger.info("Iniciando migracion de columna 'unit' -> 'unit_id' en 'products' (si aplica)")
                # Create new table schema with unit_id
                self.db.execute("""
                CREATE TABLE IF NOT EXISTS products_new (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL UNIQUE,
                    quantity REAL NOT NULL DEFAULT 0,
                    unit_id INTEGER,
                    cost_per_unit REAL NOT NULL,
                    sellable INTEGER NOT NULL DEFAULT 0
                )
                """)

                # Migrate rows from old table
                try:
                    rows = self.db.fetchall("SELECT id, name, quantity, unit, cost_per_unit, sellable FROM products")
                except Exception:
                    rows = []

                for r in rows:
                    _id, name, qty, unit_text, cost, sellable = r
                    unit_id = None
                    try:
                        
                        res = self.db.fetchone("SELECT id FROM units WHERE name = ?", (unit_text,))
                        if res:
                            unit_id = res[0]
                        else:
                            unit_id = self.db.execute("INSERT INTO units (name, active) VALUES (?, 1)", (unit_text,))
                            
                    except Exception:
                        unit_id = None

                    # Insert into new table, try preserving id
                    try:
                        self.db.execute(
                            "INSERT INTO products_new (id, name, quantity, unit_id, cost_per_unit, sellable) VALUES (?, ?, ?, ?, ?, ?)",
                            (_id, name, qty, unit_id, cost, sellable)
                        )
                    except Exception:
                        try:
                            self.db.execute(
                                "INSERT INTO products_new (name, quantity, unit_id, cost_per_unit, sellable) VALUES (?, ?, ?, ?, ?)",
                                (name, qty, unit_id, cost, sellable)
                            )
                        except Exception:
                            logger.error(f"No se pudo migrar producto {name}")

                # Replace old table with new
                try:
                    self.db.execute("ALTER TABLE products RENAME TO products_old")
                    self.db.execute("ALTER TABLE products_new RENAME TO products")
                    
                    logger.info("Migracion de products completada: ahora se usa 'unit_id'")
                    try:
                        self.db.execute("DROP TABLE IF EXISTS products_old")
                        
                    except Exception:
                        pass
                except Exception as e:
                    logger.error(f"Error renombrando tablas durante migracion: {e}")
        except Exception as e:
            logger.error(f"Error comprobando/migrando tabla products: {e}")

        logger.info("Tabla 'products' (insumos) creada/verificada")

    def add(self, name, quantity, unit, cost_per_unit, sellable=0):
        try:
            # Resolve unit name to unit_id (insert unit if missing)
            unit_id = None
            try:
                res = self.db.fetchone("SELECT id FROM units WHERE name = ?", (unit,))
                if res:
                    unit_id = res[0]
                else:
                    unit_id = self.db.execute("INSERT INTO units (name, active) VALUES (?, 1)", (unit,))
                    
            except Exception:
                unit_id = None

            last_id = self.db.execute(
                "INSERT INTO products (name, quantity, unit_id, cost_per_unit, sellable) VALUES (?, ?, ?, ?, ?)",
                (name, quantity, unit_id, cost_per_unit, int(bool(sellable)))
            )
            
            logger.info(f"Insumo agregado: {name} ({quantity} {unit})")
            return last_id
        except Exception as e:
            logger.error(f"Error al agregar insumo {name}: {e}")
            return None

    def get_all(self):
        return self.db.fetchall(
            "SELECT p.id, p.name, p.quantity, COALESCE(u.name, 'unidad') as unit, p.cost_per_unit, p.sellable "
            "FROM products p LEFT JOIN units u ON p.unit_id = u.id ORDER BY p.name"
        )

    def get_by_name(self, name):
        return self.db.fetchone(
            "SELECT p.id, p.name, p.quantity, COALESCE(u.name, 'unidad') as unit, p.cost_per_unit, p.sellable "
            "FROM products p LEFT JOIN units u ON p.unit_id = u.id WHERE p.name = ?",
            (name,)
        )

    def update_product(self, product_id, name, quantity, unit, cost_per_unit, sellable=0):
        try:
            # Resolve unit name to id
            unit_id = None
            try:
                res = self.db.fetchone("SELECT id FROM units WHERE name = ?", (unit,))
                if res:
                    unit_id = res[0]
                else:
                    unit_id = self.db.execute("INSERT INTO units (name, active) VALUES (?, 1)", (unit,))
                    
            except Exception:
                unit_id = None

            self.db.execute(
                "UPDATE products SET name = ?, quantity = ?, unit_id = ?, cost_per_unit = ?, sellable = ? WHERE id = ?",
                (name, quantity, unit_id, cost_per_unit, int(bool(sellable)), product_id)
            )
            
            logger.info(f"Insumo actualizado ID {product_id}: {name}")
            return True
        except Exception as e:
            logger.error(f"Error al actualizar insumo ID {product_id}: {e}")
            return False

    def delete_from_id(self, product_id):
        try:
            self.db.execute("DELETE FROM products WHERE id = ?", (product_id,))
            
            logger.info(f"Insumo eliminado ID {product_id}")
            return True
        except Exception as e:
            logger.error(f"Error al eliminar insumo ID {product_id}: {e}")
            return False

    def update_stock(self, product_id, new_quantity):
        self.db.execute("UPDATE products SET quantity = ? WHERE id = ?", (new_quantity, product_id))
        
        logger.info(f"Stock actualizado para insumo ID {product_id}: {new_quantity}")

    def get_by_id(self, product_id):
        return self.db.fetchone(
            "SELECT p.id, p.name, p.quantity, COALESCE(u.name, 'unidad') as unit, p.cost_per_unit, p.sellable "
            "FROM products p LEFT JOIN units u ON p.unit_id = u.id WHERE p.id = ?",
            (product_id,)
        ) # (id, name, quantity, unit, cost, sellable)
