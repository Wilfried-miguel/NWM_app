from database.db import get_db
from werkzeug.security import generate_password_hash, check_password_hash


class User:
    def __init__(self, row):
        self.id = row["id"]
        self.username = row["username"]
        self.email = row["email"]
        self.password_hash = row["password_hash"]
        self.role = row["role"]
        self.created_at = row["created_at"]

    @staticmethod
    def create(username, email, password, role="user"):
        conn = get_db()
        password_hash = generate_password_hash(password)
        try:
            conn.execute(
                "INSERT INTO users (username, email, password_hash, role) VALUES (?, ?, ?, ?)",
                (username, email, password_hash, role),
            )
            conn.commit()
            return True
        except Exception:
            return False
        finally:
            conn.close()

    @staticmethod
    def find_by_username(username):
        conn = get_db()
        row = conn.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
        conn.close()
        return User(row) if row else None

    @staticmethod
    def find_by_id(user_id):
        conn = get_db()
        row = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
        conn.close()
        return User(row) if row else None

    @staticmethod
    def get_all():
        conn = get_db()
        rows = conn.execute("SELECT * FROM users ORDER BY created_at DESC").fetchall()
        conn.close()
        return [User(r) for r in rows]

    @staticmethod
    def get_all_by_role(role):
        conn = get_db()
        rows = conn.execute(
            "SELECT * FROM users WHERE role = ? ORDER BY username", (role,)
        ).fetchall()
        conn.close()
        return [User(r) for r in rows]

    @staticmethod
    def update(user_id, username, email, role, password=None):
        conn = get_db()
        try:
            if password:
                password_hash = generate_password_hash(password)
                conn.execute(
                    "UPDATE users SET username=?, email=?, role=?, password_hash=? WHERE id=?",
                    (username, email, role, password_hash, user_id),
                )
            else:
                conn.execute(
                    "UPDATE users SET username=?, email=?, role=? WHERE id=?",
                    (username, email, role, user_id),
                )
            conn.commit()
            return True
        except Exception:
            return False
        finally:
            conn.close()

    @staticmethod
    def delete(user_id):
        conn = get_db()
        conn.execute("DELETE FROM users WHERE id = ?", (user_id,))
        conn.commit()
        conn.close()

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
