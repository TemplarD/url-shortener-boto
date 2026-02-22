"""Модуль работы с SQLite базой данных."""

import sqlite3
from contextlib import contextmanager
from pathlib import Path

DATABASE_PATH = Path(__file__).parent.parent / "urls.db"


@contextmanager
def get_connection():
    """Контекстный менеджер для подключения к БД."""
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()


def init_db():
    """Инициализация базы данных, создание таблиц."""
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS urls (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                original_url TEXT NOT NULL,
                short_code TEXT NOT NULL UNIQUE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                click_count INTEGER DEFAULT 0
            )
        """)
        conn.execute("CREATE INDEX IF NOT EXISTS idx_short_code ON urls(short_code)")
        conn.commit()


def save_url(original_url: str, short_code: str) -> None:
    """Сохранение URL в базу данных."""
    with get_connection() as conn:
        conn.execute(
            "INSERT INTO urls (original_url, short_code) VALUES (?, ?)",
            (original_url, short_code)
        )
        conn.commit()


def get_url_by_code(short_code: str) -> str | None:
    """Получение оригинального URL по короткому коду."""
    with get_connection() as conn:
        cursor = conn.execute(
            "SELECT original_url FROM urls WHERE short_code = ?",
            (short_code,)
        )
        row = cursor.fetchone()
        return row["original_url"] if row else None


def increment_click_count(short_code: str) -> None:
    """Увеличение счётчика переходов."""
    with get_connection() as conn:
        conn.execute(
            "UPDATE urls SET click_count = click_count + 1 WHERE short_code = ?",
            (short_code,)
        )
        conn.commit()
