import hashlib
import os
import sqlite3


class AuthManager:
    """
    Database terpisah khusus untuk manajemen registrasi & login user.
    """

    def __init__(self, db_path: str = "data/users_auth.db"):
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        self.db_path = db_path
        self._init_table()

    def _get_connection(self):
        return sqlite3.connect(self.db_path)

    @staticmethod
    def _hash_password(password: str) -> str:
        return hashlib.sha256(password.encode("utf-8")).hexdigest()

    def _init_table(self):
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT UNIQUE NOT NULL,
                    password_hash TEXT NOT NULL,
                    full_name TEXT NOT NULL,
                    role TEXT DEFAULT 'member'
                )
            """)

            default_users = [
                ("admin", self._hash_password("kelompok8"), "Admin Kelompok 8", "admin"),
                ("dosen", self._hash_password("dosen123"), "Putra Pribowo (Dosen)", "reviewer"),
            ]
            cursor.executemany(
                """
                INSERT OR IGNORE INTO users (username, password_hash, full_name, role)
                VALUES (?, ?, ?, ?)
                """,
                default_users,
            )
            conn.commit()

    def register_user(self, full_name: str, username: str, password: str) -> tuple[bool, str]:
        full_name = full_name.strip()
        username = username.strip().lower()

        if not full_name or not username or not password:
            return False, "Semua kolom wajib diisi."
        if len(username) < 3:
            return False, "Username minimal 3 karakter."
        if len(password) < 4:
            return False, "Password minimal 4 karakter."

        pwd_hash = self._hash_password(password)
        try:
            with self._get_connection() as conn:
                conn.execute(
                    "INSERT INTO users (username, password_hash, full_name, role) VALUES (?, ?, ?, ?)",
                    (username, pwd_hash, full_name, "member"),
                )
                conn.commit()
            return True, "Registrasi berhasil! Silakan pindah ke tab Login."
        except sqlite3.IntegrityError:
            return False, f"Username '{username}' sudah dipakai, silakan pilih yang lain."

    def verify_login(self, username: str, password: str) -> dict | None:
        pwd_hash = self._hash_password(password)
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT username, full_name, role FROM users WHERE username = ? AND password_hash = ?",
                (username.strip().lower(), pwd_hash),
            )
            row = cursor.fetchone()
            if row:
                return {"username": row[0], "full_name": row[1], "role": row[2]}
        return None
