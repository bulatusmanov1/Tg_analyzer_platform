import hashlib
import hmac
import os
import sqlite3
from datetime import datetime

import config

PBKDF2_ROUNDS = 200_000
MIN_PASSWORD_LENGTH = 6


class Users:
    """
    Пользователи веб-интерфейса. Хранятся в том же файле SQLite, но в отдельной таблице users,
    поэтому класс Telegram_DB и таблицы messages/deadlines не затрагиваются
    """

    def __init__(self, db_path: str = None):
        self.db_path = db_path or config.DB_PATH
        with self.connect() as conn:
            conn.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    login TEXT UNIQUE NOT NULL,
                    display_name TEXT,
                    password_hash TEXT NOT NULL,
                    salt TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    api_id TEXT,
                    api_hash TEXT
                );
            ''')

    def connect(self):
        """
        Новое соединение на каждую операцию: обработчики Flet работают в разных потоках
        """
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return closing_connection(conn)

    @staticmethod
    def hash_password(password: str, salt: bytes) -> str:
        return hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, PBKDF2_ROUNDS).hex()

    def register(self, login: str, password: str, display_name: str = "") -> tuple[dict | None, str]:
        """
        Возвращает (пользователь, "") или (None, текст ошибки)
        """
        login = login.strip().lower()
        if len(login) < 3:
            return None, "Логин должен быть не короче 3 символов"
        if len(password) < MIN_PASSWORD_LENGTH:
            return None, f"Пароль должен быть не короче {MIN_PASSWORD_LENGTH} символов"
        salt = os.urandom(16)
        try:
            with self.connect() as conn:
                conn.execute(
                    "INSERT INTO users (login, display_name, password_hash, salt, created_at) VALUES (?, ?, ?, ?, ?);",
                    (login, display_name.strip() or login, self.hash_password(password, salt), salt.hex(),
                     datetime.now().strftime(config.DATETIME_FORMAT)))
        except sqlite3.IntegrityError:
            return None, "Такой логин уже занят"
        return self.authenticate(login, password)[0], ""

    def authenticate(self, login: str, password: str) -> tuple[dict | None, str]:
        with self.connect() as conn:
            row = conn.execute("SELECT * FROM users WHERE login = ?;", (login.strip().lower(),)).fetchone()
        if row is None or not hmac.compare_digest(
                row["password_hash"], self.hash_password(password, bytes.fromhex(row["salt"]))):
            return None, "Неверный логин или пароль"
        return dict(row), ""

    def get(self, user_id) -> dict | None:
        with self.connect() as conn:
            row = conn.execute("SELECT * FROM users WHERE id = ?;", (user_id,)).fetchone()
        return dict(row) if row else None

    def save_api(self, user_id: int, api_id: str, api_hash: str):
        with self.connect() as conn:
            conn.execute("UPDATE users SET api_id = ?, api_hash = ? WHERE id = ?;",
                         (api_id.strip() or None, api_hash.strip() or None, user_id))

    def change_password(self, user_id: int, old: str, new: str) -> str:
        """
        Возвращает "" при успехе или текст ошибки
        """
        user = self.get(user_id)
        if user is None or self.authenticate(user["login"], old)[0] is None:
            return "Текущий пароль указан неверно"
        if len(new) < MIN_PASSWORD_LENGTH:
            return f"Новый пароль должен быть не короче {MIN_PASSWORD_LENGTH} символов"
        salt = os.urandom(16)
        with self.connect() as conn:
            conn.execute("UPDATE users SET password_hash = ?, salt = ? WHERE id = ?;",
                         (self.hash_password(new, salt), salt.hex(), user_id))
        return ""


class closing_connection:
    """
    Контекст: commit при успехе, rollback при ошибке и в любом случае close
    (штатный `with sqlite3.connect()` соединение не закрывает)
    """

    def __init__(self, conn):
        self.conn = conn

    def __enter__(self):
        return self.conn

    def __exit__(self, exc_type, exc, tb):
        try:
            self.conn.rollback() if exc_type else self.conn.commit()
        finally:
            self.conn.close()
        return False
