from database.db import get_db


class DeleteRequest:
    def __init__(self, row):
        self.id = row["id"]
        self.product_id = row["product_id"]
        self.requested_by = row["requested_by"]
        self.reason = row["reason"]
        self.status = row["status"]
        self.resolved_by = row["resolved_by"]
        self.resolved_at = row["resolved_at"]
        self.created_at = row["created_at"]

    @staticmethod
    def create(product_id, requested_by, reason):
        conn = get_db()
        # Un seul demande en attente par produit
        existing = conn.execute(
            "SELECT id FROM delete_requests WHERE product_id=? AND status='en_attente'",
            (product_id,),
        ).fetchone()
        if existing:
            conn.close()
            return False
        conn.execute(
            "INSERT INTO delete_requests (product_id, requested_by, reason) VALUES (?, ?, ?)",
            (product_id, requested_by, reason),
        )
        conn.commit()
        conn.close()
        return True

    @staticmethod
    def get_all():
        conn = get_db()
        rows = conn.execute("""
            SELECT dr.*, p.name AS product_name,
                   u1.username AS requester,
                   u2.username AS resolver
            FROM delete_requests dr
            JOIN products p ON dr.product_id = p.id
            JOIN users u1 ON dr.requested_by = u1.id
            LEFT JOIN users u2 ON dr.resolved_by = u2.id
            ORDER BY dr.created_at DESC
        """).fetchall()
        conn.close()
        return rows

    @staticmethod
    def get_pending():
        conn = get_db()
        rows = conn.execute("""
            SELECT dr.*, p.name AS product_name, u.username AS requester
            FROM delete_requests dr
            JOIN products p ON dr.product_id = p.id
            JOIN users u ON dr.requested_by = u.id
            WHERE dr.status = 'en_attente'
            ORDER BY dr.created_at ASC
        """).fetchall()
        conn.close()
        return rows

    @staticmethod
    def approve(request_id, resolved_by):
        conn = get_db()
        req = conn.execute(
            "SELECT * FROM delete_requests WHERE id=? AND status='en_attente'",
            (request_id,),
        ).fetchone()
        if req:
            conn.execute(
                """UPDATE delete_requests SET status='approuve', resolved_by=?,
                   resolved_at=CURRENT_TIMESTAMP WHERE id=?""",
                (resolved_by, request_id),
            )
            conn.execute("DELETE FROM products WHERE id=?", (req["product_id"],))
            conn.commit()
        conn.close()

    @staticmethod
    def reject(request_id, resolved_by):
        conn = get_db()
        conn.execute(
            """UPDATE delete_requests SET status='rejete', resolved_by=?,
               resolved_at=CURRENT_TIMESTAMP WHERE id=?""",
            (resolved_by, request_id),
        )
        conn.commit()
        conn.close()

    @staticmethod
    def count_pending():
        conn = get_db()
        row = conn.execute(
            "SELECT COUNT(*) AS cnt FROM delete_requests WHERE status='en_attente'"
        ).fetchone()
        conn.close()
        return row["cnt"]
