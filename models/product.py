from database.db import get_db


class Product:
    def __init__(self, row):
        self.id = row["id"]
        self.name = row["name"]
        self.description = row["description"]
        self.price = row["price"]
        self.category = row["category"]
        self.image_path = row["image_path"]
        self.created_at = row["created_at"]
        self.updated_at = row["updated_at"]

    @staticmethod
    def create(name, description, price, category, image_path=None):
        conn = get_db()
        cursor = conn.execute(
            "INSERT INTO products (name, description, price, category, image_path) VALUES (?, ?, ?, ?, ?)",
            (name, description, price, category, image_path),
        )
        product_id = cursor.lastrowid
        # Create stock entry with 0 quantity
        conn.execute("INSERT INTO stock (product_id, quantity) VALUES (?, 0)", (product_id,))
        conn.commit()
        conn.close()
        return product_id

    @staticmethod
    def find_by_id(product_id):
        conn = get_db()
        row = conn.execute("SELECT * FROM products WHERE id = ?", (product_id,)).fetchone()
        conn.close()
        return Product(row) if row else None

    @staticmethod
    def get_all(search=None, category=None):
        conn = get_db()
        query = "SELECT * FROM products WHERE 1=1"
        params = []
        if search:
            query += " AND (name LIKE ? OR description LIKE ?)"
            params.extend([f"%{search}%", f"%{search}%"])
        if category:
            query += " AND category = ?"
            params.append(category)
        query += " ORDER BY created_at DESC"
        rows = conn.execute(query, params).fetchall()
        conn.close()
        return [Product(r) for r in rows]

    @staticmethod
    def get_categories():
        conn = get_db()
        rows = conn.execute(
            "SELECT DISTINCT category FROM products WHERE category IS NOT NULL AND category != '' ORDER BY category"
        ).fetchall()
        conn.close()
        return [r["category"] for r in rows]

    @staticmethod
    def update(product_id, name, description, price, category, image_path=None):
        conn = get_db()
        if image_path:
            conn.execute(
                "UPDATE products SET name=?, description=?, price=?, category=?, image_path=?, updated_at=CURRENT_TIMESTAMP WHERE id=?",
                (name, description, price, category, image_path, product_id),
            )
        else:
            conn.execute(
                "UPDATE products SET name=?, description=?, price=?, category=?, updated_at=CURRENT_TIMESTAMP WHERE id=?",
                (name, description, price, category, product_id),
            )
        conn.commit()
        conn.close()

    @staticmethod
    def delete(product_id):
        conn = get_db()
        conn.execute("DELETE FROM products WHERE id = ?", (product_id,))
        conn.commit()
        conn.close()
