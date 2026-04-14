from database.db import get_db


class SupplierOrder:
    def __init__(self, row):
        self.id = row["id"]
        self.product_id = row["product_id"]
        self.requested_by = row["requested_by"]
        self.supplier_name = row["supplier_name"]
        self.quantity = row["quantity"]
        self.status = row["status"]
        self.notes = row["notes"]
        self.created_at = row["created_at"]
        self.received_at = row["received_at"]

    @staticmethod
    def create(product_id, requested_by, supplier_name, quantity, notes=None):
        conn = get_db()
        conn.execute(
            """INSERT INTO supplier_orders
               (product_id, requested_by, supplier_name, quantity, notes)
               VALUES (?, ?, ?, ?, ?)""",
            (product_id, requested_by, supplier_name, quantity, notes),
        )
        conn.commit()
        conn.close()

    @staticmethod
    def get_all():
        conn = get_db()
        rows = conn.execute("""
            SELECT so.*, p.name AS product_name, u.username AS requester
            FROM supplier_orders so
            JOIN products p ON so.product_id = p.id
            JOIN users u ON so.requested_by = u.id
            ORDER BY so.created_at DESC
        """).fetchall()
        conn.close()
        return rows

    @staticmethod
    def find_by_id(order_id):
        conn = get_db()
        row = conn.execute("SELECT * FROM supplier_orders WHERE id = ?", (order_id,)).fetchone()
        conn.close()
        return row

    @staticmethod
    def mark_received(order_id):
        conn = get_db()
        order = conn.execute("SELECT * FROM supplier_orders WHERE id = ?", (order_id,)).fetchone()
        if order and order["status"] == "en_attente":
            conn.execute(
                "UPDATE supplier_orders SET status='recu', received_at=CURRENT_TIMESTAMP WHERE id=?",
                (order_id,),
            )
            # Update stock
            conn.execute(
                "UPDATE stock SET quantity = quantity + ?, updated_at=CURRENT_TIMESTAMP WHERE product_id=?",
                (order["quantity"], order["product_id"]),
            )
            conn.commit()
        conn.close()

    @staticmethod
    def cancel(order_id):
        conn = get_db()
        conn.execute(
            "UPDATE supplier_orders SET status='annule' WHERE id=? AND status='en_attente'",
            (order_id,),
        )
        conn.commit()
        conn.close()

    @staticmethod
    def count_pending():
        conn = get_db()
        row = conn.execute(
            "SELECT COUNT(*) AS cnt FROM supplier_orders WHERE status='en_attente'"
        ).fetchone()
        conn.close()
        return row["cnt"]
