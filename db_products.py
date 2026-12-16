"""Загрузка товаров из БД в объекты класса Product (вариант 13)."""

import sqlite3
from pathlib import Path

from config import DB_PATH
from models import Product


def get_product_sizes(product_id):
    """
    Возвращает список размеров товара.

    У книг нет ни столбца «размер», ни таблицы «Размер» —
    тогда список пустой, форма покажет «—».

    :param product_id: id товара
    :return: список строк
    """
    db_file = Path(DB_PATH)
    if not db_file.is_file():
        raise FileNotFoundError(f"Файл базы не найден: {db_file}")
    conn = sqlite3.connect(db_file)
    try:
        cur = conn.cursor()
        tables = {
            row[0] for row in cur.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
            )
        }
        if "Размер" in tables:
            cur.execute(
                "SELECT размер FROM Размер WHERE товар_id = ? ORDER BY размер",
                (product_id,),
            )
            return [str(row[0]) for row in cur.fetchall() if row[0]]
        columns = {row[1] for row in cur.execute("PRAGMA table_info(Товар)")}
        if "размер" in columns:
            cur.execute(
                "SELECT DISTINCT размер FROM Товар WHERE id = ?",
                (product_id,),
            )
            return [str(row[0]) for row in cur.fetchall() if row[0]]
        return []
    finally:
        conn.close()


def get_all_products():
    """Возвращает список объектов Product из БД."""
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT * FROM Товар ORDER BY id")
    rows = cur.fetchall()
    conn.close()

    products = []
    for row in rows:
        # Индексы варианта 13:
        # 0:id, 1:жанр, 2:автор, 3:название, 4:цена, 5:количество, 6:обложка
        product = Product(
            product_id=row[0],
            genre=row[1],
            author=row[2],
            name=row[3],
            price=row[4],
            quantity=row[5],
            cover=row[6] or ""
        )
        products.append(product)
    return products


def get_products_by_category(genre):
    """Возвращает список объектов Product по жанру."""
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT * FROM Товар WHERE жанр = ?", (genre,))
    rows = cur.fetchall()
    conn.close()

    products = []
    for row in rows:
        product = Product(
            product_id=row[0],
            genre=row[1],
            author=row[2],
            name=row[3],
            price=row[4],
            quantity=row[5],
            cover=row[6] or ""
        )
        products.append(product)
    return products


def get_products_low_stock():
    """Возвращает товары с количеством ≤ 3."""
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT * FROM Товар WHERE количество <= 3")
    rows = cur.fetchall()
    conn.close()

    products = []
    for row in rows:
        product = Product(
            product_id=row[0],
            genre=row[1],
            author=row[2],
            name=row[3],
            price=row[4],
            quantity=row[5],
            cover=row[6] or ""
        )
        products.append(product)
    return products


def print_catalog_with_highlight(products):
    """Выводит каталог с подсветкой для товаров ≤3."""
    print(f"\n{'=' * 70}")
    print(f"КАТАЛОГ ({len(products)} товаров)")
    print("=" * 70)
    for p in products:
        highlight = "⚠️" if p.quantity <= 3 else "  "
        print(f"{highlight} {p.info()}")
    print("=" * 70)


if __name__ == "__main__":
    print("1. Все товары:")
    print_catalog_with_highlight(get_all_products())

    print("\n2. Товары жанра «Фантастика»:")
    print_catalog_with_highlight(get_products_by_category("Фантастика"))

    print("\n3. Товары с низким остатком (≤3):")
    print_catalog_with_highlight(get_products_low_stock())
