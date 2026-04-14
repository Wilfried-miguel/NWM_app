from database.db import get_db


class UserSession:

    @staticmethod
    def open_session(user_id):
        """Enregistre la connexion d'un utilisateur."""
        conn = get_db()
        cursor = conn.execute(
            "INSERT INTO user_sessions (user_id) VALUES (?)", (user_id,)
        )
        session_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return session_id

    @staticmethod
    def close_session(session_id):
        """Enregistre la déconnexion et calcule la durée."""
        conn = get_db()
        conn.execute("""
            UPDATE user_sessions
            SET logout_at = CURRENT_TIMESTAMP,
                duration_minutes = CAST(
                    (julianday(CURRENT_TIMESTAMP) - julianday(login_at)) * 1440
                AS INTEGER)
            WHERE id = ? AND logout_at IS NULL
        """, (session_id,))
        conn.commit()
        conn.close()

    @staticmethod
    def close_open_sessions(user_id):
        """Ferme toute session ouverte pour cet utilisateur (ex: crash)."""
        conn = get_db()
        conn.execute("""
            UPDATE user_sessions
            SET logout_at = CURRENT_TIMESTAMP,
                duration_minutes = CAST(
                    (julianday(CURRENT_TIMESTAMP) - julianday(login_at)) * 1440
                AS INTEGER)
            WHERE user_id = ? AND logout_at IS NULL
        """, (user_id,))
        conn.commit()
        conn.close()

    @staticmethod
    def get_sessions_for_seller(user_id):
        """Retourne toutes les sessions d'un vendeur avec ses ventes."""
        conn = get_db()
        rows = conn.execute("""
            SELECT us.*,
                   COUNT(s.id) AS nb_ventes,
                   COALESCE(SUM(s.total_price), 0) AS total_ventes
            FROM user_sessions us
            LEFT JOIN sales s
                ON s.user_id = us.user_id
                AND s.sale_date >= us.login_at
                AND (s.sale_date <= us.logout_at OR us.logout_at IS NULL)
            WHERE us.user_id = ?
            GROUP BY us.id
            ORDER BY us.login_at DESC
        """, (user_id,)).fetchall()
        conn.close()
        return rows

    @staticmethod
    def get_all_seller_sessions():
        """Toutes les sessions des vendeurs pour l'admin."""
        conn = get_db()
        rows = conn.execute("""
            SELECT us.*, u.username, u.role,
                   COUNT(s.id) AS nb_ventes,
                   COALESCE(SUM(s.total_price), 0) AS total_ventes
            FROM user_sessions us
            JOIN users u ON us.user_id = u.id
            LEFT JOIN sales s
                ON s.user_id = us.user_id
                AND s.sale_date >= us.login_at
                AND (s.sale_date <= us.logout_at OR us.logout_at IS NULL)
            WHERE u.role = 'seller'
            GROUP BY us.id
            ORDER BY us.login_at DESC
        """).fetchall()
        conn.close()
        return rows

    @staticmethod
    def get_sales_during_session(user_id, login_at, logout_at):
        """Retourne les ventes faites pendant une session."""
        conn = get_db()
        query = """
            SELECT s.*, p.name AS product_name
            FROM sales s
            JOIN products p ON s.product_id = p.id
            WHERE s.user_id = ? AND s.sale_date >= ?
        """
        params = [user_id, login_at]
        if logout_at:
            query += " AND s.sale_date <= ?"
            params.append(logout_at)
        query += " ORDER BY s.sale_date ASC"
        rows = conn.execute(query, params).fetchall()
        conn.close()
        return rows

    @staticmethod
    def get_sellers_summary():
        """Résumé par vendeur : total sessions, heures travaillées, ventes."""
        conn = get_db()
        rows = conn.execute("""
            SELECT u.id, u.username,
                   COUNT(DISTINCT us.id) AS nb_sessions,
                   COALESCE(SUM(us.duration_minutes), 0) AS total_minutes,
                   COUNT(s.id) AS nb_ventes,
                   COALESCE(SUM(s.total_price), 0) AS total_ca
            FROM users u
            LEFT JOIN user_sessions us ON us.user_id = u.id
            LEFT JOIN sales s ON s.user_id = u.id
            WHERE u.role = 'seller'
            GROUP BY u.id
            ORDER BY total_ca DESC
        """).fetchall()
        conn.close()
        return rows
