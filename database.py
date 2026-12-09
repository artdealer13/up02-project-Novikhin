"""Чтение товаров для каталога (вариант 13 — книги)."""

import sqlite3

from config import DB_PATH


def get_all_products():
    """Возвращает строки таблицы «Товар» как кортежи, по id."""
    conn = sqlite3.connect(DB_PATH)
    try:
        cur = conn.cursor()
        cur.execute("SELECT * FROM Товар ORDER BY id")
        return cur.fetchall()
    finally:
        conn.close()
