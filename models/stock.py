from database.db import get_db


class Stock:
    def __init__(self, row):
        self.id = row["id"]
        self.product_id = row["product_id"]
        self.quantity = row["quantity"]
        self.min_quantity = row["min_quantity"]
        self.updated_at = row["updated_at"]

    @staticmethod
    def find_by_product(product_id):
        conn = get_db()
        row = conn.execute("SELECT * FROM stock WHERE product_id = ?", (product_id,)).fetchone()
        conn.close()
        return Stock(row) if row else None

    @staticmethod
    def get_all_with_products():
        conn = get_db()
        rows = conn.execute("""
            SELECT s.*, p.name, p.category, p.price
            FROM stock s
            JOIN products p ON s.product_id = p.id
            ORDER BY p.name
        """).fetchall()
        conn.close()
        return rows

    @staticmethod
    def update(product_id, quantity, min_quantity):
        conn = get_db()
        conn.execute(
            "UPDATE stock SET quantity=?, min_quantity=?, updated_at=CURRENT_TIMESTAMP WHERE product_id=?",
            (quantity, min_quantity, product_id),
        )
        conn.commit()
        conn.close()

    @staticmethod
    def get_low_stock():
        conn = get_db()
        rows = conn.execute("""
            SELECT s.*, p.name, p.category
            FROM stock s
            JOIN products p ON s.product_id = p.id
            WHERE s.quantity <= s.min_quantity
            ORDER BY s.quantity ASC
        """).fetchall()
        conn.close()
        return rows
