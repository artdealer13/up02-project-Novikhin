"""Загрузка заказов из БД (вариант 13)."""

import sqlite3
from config import DB_PATH
from models import Product, Order


def get_product_by_id(product_id):
    """Возвращает объект Product по id."""
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT * FROM Товар WHERE id = ?", (product_id,))
    row = cur.fetchone()
    conn.close()
    if not row:
        return None
    return Product(
        product_id=row[0],
        genre=row[1],
        author=row[2],
        name=row[3],
        price=row[4],
        quantity=row[5],
        cover=row[6] or ""
    )


def get_all_orders():
    """Возвращает список объектов Order."""
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT * FROM Заказ ORDER BY id")
    rows = cur.fetchall()
    conn.close()

    orders = []
    for row in rows:
        product = get_product_by_id(row[3])  # товар_id
        if product:
            order = Order(
                order_id=row[0],
                date=row[1],
                client=row[2],
                product=product,
                quantity=row[4]
            )
            orders.append(order)
    return orders


def print_orders(orders):
    print(f"\nВсего заказов: {len(orders)}\n")
    for o in orders:
        print(o.info())
        print("-" * 60)


if __name__ == "__main__":
    orders = get_all_orders()
    print_orders(orders)
