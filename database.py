"""Чтение товаров для каталога (вариант 13 — книги)."""

import sqlite3
from pathlib import Path

from config import DB_PATH


def get_all_products():
    """Возвращает строки таблицы «Товар» как кортежи, по id."""
    db_file = Path(DB_PATH)
    if not db_file.is_file():
        raise FileNotFoundError(f"Файл базы не найден: {db_file}")
    conn = sqlite3.connect(db_file)
    try:
        cur = conn.cursor()
        cur.execute("SELECT * FROM Товар ORDER BY id")
        return cur.fetchall()
    finally:
        conn.close()
