from database.db import get_db


class SupplierPayment:

    @staticmethod
    def create(order_id, paid_by, amount, payment_method, notes=None):
        conn = get_db()
        conn.execute(
            """INSERT INTO supplier_payments
               (order_id, paid_by, amount, payment_method, notes)
               VALUES (?, ?, ?, ?, ?)""",
            (order_id, paid_by, float(amount), payment_method, notes),
        )
        # Marquer la commande comme payée
        conn.execute(
            "UPDATE supplier_orders SET status='paye' WHERE id=? AND status='recu'",
            (order_id,),
        )
        conn.commit()
        conn.close()

    @staticmethod
    def get_all():
        conn = get_db()
        rows = conn.execute("""
            SELECT sp.*, so.supplier_name, so.quantity AS ordered_qty,
                   p.name AS product_name,
                   u.username AS paid_by_username
            FROM supplier_payments sp
            JOIN supplier_orders so ON sp.order_id = so.id
            JOIN products p ON so.product_id = p.id
            JOIN users u ON sp.paid_by = u.id
            ORDER BY sp.paid_at DESC
        """).fetchall()
        conn.close()
        return rows

    @staticmethod
    def get_for_manager(user_id):
        """Paiements effectués par un gestionnaire spécifique."""
        conn = get_db()
        rows = conn.execute("""
            SELECT sp.*, so.supplier_name, so.quantity AS ordered_qty,
                   p.name AS product_name
            FROM supplier_payments sp
            JOIN supplier_orders so ON sp.order_id = so.id
            JOIN products p ON so.product_id = p.id
            WHERE sp.paid_by = ?
            ORDER BY sp.paid_at DESC
        """, (user_id,)).fetchall()
        conn.close()
        return rows

    @staticmethod
    def get_manager_activity(user_id):
        """Toute l'activité d'un gestionnaire : commandes + paiements."""
        conn = get_db()
        orders = conn.execute("""
            SELECT so.*, p.name AS product_name, 'commande' AS type
            FROM supplier_orders so
            JOIN products p ON so.product_id = p.id
            WHERE so.requested_by = ?
            ORDER BY so.created_at DESC
        """, (user_id,)).fetchall()
        payments = conn.execute("""
            SELECT sp.*, so.supplier_name, p.name AS product_name, 'paiement' AS type
            FROM supplier_payments sp
            JOIN supplier_orders so ON sp.order_id = so.id
            JOIN products p ON so.product_id = p.id
            WHERE sp.paid_by = ?
            ORDER BY sp.paid_at DESC
        """, (user_id,)).fetchall()
        conn.close()
        return orders, payments

    @staticmethod
    def get_stats():
        conn = get_db()
        row = conn.execute("""
            SELECT COUNT(*) AS total_payments,
                   COALESCE(SUM(amount), 0) AS total_paid
            FROM supplier_payments
        """).fetchone()
        conn.close()
        return row
