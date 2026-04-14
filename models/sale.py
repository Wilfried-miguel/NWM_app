from database.db import get_db


class Sale:
    def __init__(self, row):
        self.id = row["id"]
        self.product_id = row["product_id"]
        self.user_id = row["user_id"]
        self.quantity = row["quantity"]
        self.unit_price = row["unit_price"]
        self.total_price = row["total_price"]
        self.sale_date = row["sale_date"]

    @staticmethod
    def create(product_id, user_id, quantity, unit_price):
        total_price = quantity * unit_price
        conn = get_db()
        conn.execute(
            "INSERT INTO sales (product_id, user_id, quantity, unit_price, total_price) VALUES (?, ?, ?, ?, ?)",
            (product_id, user_id, quantity, unit_price, total_price),
        )
        # Decrease stock
        conn.execute(
            "UPDATE stock SET quantity = quantity - ?, updated_at=CURRENT_TIMESTAMP WHERE product_id = ?",
            (quantity, product_id),
        )
        conn.commit()
        conn.close()

    @staticmethod
    def get_all():
        conn = get_db()
        rows = conn.execute("""
            SELECT s.*, p.name AS product_name, u.username
            FROM sales s
            JOIN products p ON s.product_id = p.id
            JOIN users u ON s.user_id = u.id
            ORDER BY s.sale_date DESC
        """).fetchall()
        conn.close()
        return rows

    @staticmethod
    def get_stats():
        conn = get_db()
        stats = conn.execute("""
            SELECT
                COUNT(*) AS total_sales,
                SUM(total_price) AS total_revenue,
                SUM(quantity) AS total_items
            FROM sales
        """).fetchone()
        conn.close()
        return stats

    @staticmethod
    def get_monthly():
        conn = get_db()
        rows = conn.execute("""
            SELECT strftime('%Y-%m', sale_date) AS month,
                   SUM(total_price) AS revenue,
                   COUNT(*) AS count
            FROM sales
            GROUP BY month
            ORDER BY month DESC
            LIMIT 12
        """).fetchall()
        conn.close()
        return rows

    @staticmethod
    def get_top_products():
        conn = get_db()
        rows = conn.execute("""
            SELECT p.name, SUM(s.quantity) AS total_qty, SUM(s.total_price) AS total_revenue
            FROM sales s
            JOIN products p ON s.product_id = p.id
            GROUP BY s.product_id
            ORDER BY total_qty DESC
            LIMIT 5
        """).fetchall()
        conn.close()
        return rows
