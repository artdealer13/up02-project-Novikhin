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
    """Возвращает список объектов Order — по одной записи на позицию."""
    from order_manager import get_connection

    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        SELECT Заказ.id, Заказ.дата, Заказ.клиент,
               Состав_заказа.товар_id, Состав_заказа.количество
        FROM Заказ
        JOIN Состав_заказа ON Заказ.id = Состав_заказа.заказ_id
        ORDER BY Заказ.id, Состав_заказа.id
        """
    )
    rows = cur.fetchall()
    conn.close()

    orders = []
    for row in rows:
        product = get_product_by_id(row[3])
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
