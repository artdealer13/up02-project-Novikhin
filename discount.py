"""Расчёт цены книги со скидкой (вариант 13).

Скидка 25%, если у товара не было заказов
в предыдущем календарном месяце относительно даты расчёта.
"""

from datetime import timedelta


def get_previous_month_range(date):
    """
    Возвращает (начало, конец) предыдущего месяца.

    :param date: дата расчёта
    :return: (start_date, end_date) в формате YYYY-MM-DD
    """
    first_day = date.replace(day=1)
    last_day_prev = first_day - timedelta(days=1)
    first_day_prev = last_day_prev.replace(day=1)
    return (
        first_day_prev.strftime("%Y-%m-%d"),
        last_day_prev.strftime("%Y-%m-%d"),
    )


def has_orders_in_previous_month(product_id, date):
    """
    Есть ли заказы товара в предыдущем месяце?

    :param product_id: id товара
    :param date: дата расчёта
    :return: True / False
    """
    start, end = get_previous_month_range(date)
    from order_manager import get_connection

    conn = get_connection()
    try:
        cur = conn.cursor()
        # BETWEEN включает обе границы: и 1-е, и последнее число месяца.
        # Товар теперь в «Состав_заказа», дата — в шапке «Заказ».
        cur.execute(
            "SELECT COUNT(*) FROM Заказ "
            "JOIN Состав_заказа ON Заказ.id = Состав_заказа.заказ_id "
            "WHERE Состав_заказа.товар_id = ? AND Заказ.дата BETWEEN ? AND ?",
            (product_id, start, end),
        )
        count = cur.fetchone()[0]
    finally:
        conn.close()
    return count > 0


def calculate_price_with_discount(product_id, price, date):
    """
    Рассчитывает цену со скидкой 25%.

    Есть заказы в прошлом месяце — цена без скидки.
    Заказов нет (в том числе если их не было вообще) — цена × 0.75.

    :param product_id: id товара
    :param price: базовая цена
    :param date: дата расчёта
    :return: цена со скидкой или без
    """
    if has_orders_in_previous_month(product_id, date):
        return price
    return price * 0.75
