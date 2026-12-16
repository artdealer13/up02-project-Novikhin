"""Работа с заказами (вариант 13 — книги)."""

from datetime import datetime
from pathlib import Path

import sqlite3

from config import DB_PATH

LOG_PATH = Path(__file__).resolve().parent / "orders.log"


def get_connection():
    """Соединение с БД. Нет файла — ошибка, а не пустая база."""
    db_file = Path(DB_PATH)
    if not db_file.is_file():
        raise FileNotFoundError(f"Файл базы не найден: {db_file}")
    return sqlite3.connect(db_file)


def _log_order(message):
    """Пишет строку в orders.log. Сбой записи заказ не отменяет."""
    try:
        with LOG_PATH.open("a", encoding="utf-8") as log_file:
            log_file.write(f"{datetime.now():%Y-%m-%d %H:%M:%S} — {message}\n")
    except OSError:
        pass


def add_order_to_db(client, product_id, quantity, size=None):
    """
    Добавляет новый заказ в БД. Дата — сегодня, формат YYYY-MM-DD.

    :param client: ФИО клиента
    :param product_id: id товара
    :param quantity: количество
    :param size: размер, если есть; в таблице «Заказ» столбца нет
    :return: id заказа
    """
    conn = get_connection()
    try:
        cur = conn.cursor()
        order_date = datetime.now().strftime("%Y-%m-%d")
        cur.execute(
            "INSERT INTO Заказ (дата, клиент, товар_id, количество) "
            "VALUES (?, ?, ?, ?)",
            (order_date, client, product_id, quantity),
        )
        conn.commit()
        order_id = cur.lastrowid
        _log_order(
            f"Заказ: клиент={client}, товар={product_id}, "
            f"кол-во={quantity}, размер={size or '—'}, "
            f"дата={order_date}, id={order_id}"
        )
        return order_id
    finally:
        conn.close()


def update_product_quantity(product_id, new_quantity):
    """
    Обновляет количество товара в БД.

    :param product_id: id товара
    :param new_quantity: новое количество
    """
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            "UPDATE Товар SET количество = ? WHERE id = ?",
            (new_quantity, product_id),
        )
        conn.commit()
    finally:
        conn.close()


def get_last_order_id():
    """
    Возвращает id последнего заказа.

    :return: id или None
    """
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("SELECT MAX(id) FROM Заказ")
        row = cur.fetchone()
        return row[0] if row else None
    finally:
        conn.close()


def get_product_quantity(product_id):
    """
    Возвращает количество товара по id.

    :param product_id: id товара
    :return: количество или 0
    """
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("SELECT количество FROM Товар WHERE id = ?", (product_id,))
        row = cur.fetchone()
        if not row or row[0] is None:
            return 0
        return row[0]
    finally:
        conn.close()
