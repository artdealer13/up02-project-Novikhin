"""Работа с заказами (вариант 13 — книги)."""

from datetime import datetime
from pathlib import Path

import sqlite3

from config import DB_PATH

LOG_PATH = Path(__file__).resolve().parent / "orders.log"
STOCK_LOG_PATH = Path(__file__).resolve().parent / "stock.log"
EDIT_LOG_PATH = Path(__file__).resolve().parent / "edit.log"

_CREATE_ITEMS = """
CREATE TABLE IF NOT EXISTS Состав_заказа (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    заказ_id INTEGER NOT NULL,
    товар_id INTEGER NOT NULL,
    размер TEXT,
    количество INTEGER NOT NULL,
    цена REAL NOT NULL,
    FOREIGN KEY (заказ_id) REFERENCES Заказ(id) ON DELETE CASCADE,
    FOREIGN KEY (товар_id) REFERENCES Товар(id)
)
"""


def get_connection():
    """Соединение с БД. Нет файла — ошибка, а не пустая база."""
    db_file = Path(DB_PATH)
    if not db_file.is_file():
        raise FileNotFoundError(f"Файл базы не найден: {db_file}")
    conn = sqlite3.connect(db_file)
    _ensure_schema(conn)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def _log_order(message):
    """Пишет строку в orders.log. Сбой записи заказ не отменяет."""
    try:
        with LOG_PATH.open("a", encoding="utf-8") as log_file:
            log_file.write(f"{datetime.now():%Y-%m-%d %H:%M:%S} — {message}\n")
    except OSError:
        pass


def _log_stock(message):
    """Пишет строку в stock.log."""
    try:
        with STOCK_LOG_PATH.open("a", encoding="utf-8") as log_file:
            log_file.write(f"{datetime.now():%Y-%m-%d %H:%M:%S} — {message}\n")
    except OSError:
        pass


def _log_edit(message):
    """Пишет строку в edit.log."""
    try:
        with EDIT_LOG_PATH.open("a", encoding="utf-8") as log_file:
            log_file.write(f"{datetime.now():%Y-%m-%d %H:%M:%S} — {message}\n")
    except OSError:
        pass


def _ensure_schema(conn):
    """
    Таблица «Состав_заказа» и шапка «Заказ» без товар_id/количество.

    Старые три заказа переносятся в состав, чтобы скидка и история не пропали.
    Размер — TEXT: у книг нет числа, пишем «—» или NULL.
    """
    conn.execute("PRAGMA foreign_keys = OFF")
    cur = conn.cursor()
    cur.execute(_CREATE_ITEMS)
    columns = {row[1] for row in cur.execute("PRAGMA table_info(Заказ)")}
    if "товар_id" in columns:
        cur.execute("SELECT COUNT(*) FROM Состав_заказа")
        if cur.fetchone()[0] == 0:
            cur.execute(
                """
                INSERT INTO Состав_заказа
                    (заказ_id, товар_id, размер, количество, цена)
                SELECT Заказ.id, Заказ.товар_id, NULL, Заказ.количество, Товар.цена
                FROM Заказ
                JOIN Товар ON Товар.id = Заказ.товар_id
                """
            )
        cur.execute(
            """
            CREATE TABLE Заказ_new (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                дата TEXT NOT NULL,
                клиент TEXT NOT NULL
            )
            """
        )
        cur.execute(
            "INSERT INTO Заказ_new (id, дата, клиент) "
            "SELECT id, дата, клиент FROM Заказ"
        )
        cur.execute("DROP TABLE Заказ")
        cur.execute("ALTER TABLE Заказ_new RENAME TO Заказ")
        cur.execute("DELETE FROM sqlite_sequence WHERE name = 'Заказ'")
        cur.execute(
            "INSERT INTO sqlite_sequence(name, seq) "
            "SELECT 'Заказ', IFNULL(MAX(id), 0) FROM Заказ"
        )
    conn.commit()


def add_order_to_db(client, date=None):
    """
    Добавляет шапку заказа: дата и клиент.

    :param client: ФИО клиента
    :param date: дата YYYY-MM-DD, по умолчанию сегодня
    :return: id заказа
    """
    if date is None:
        date = datetime.now().strftime("%Y-%m-%d")
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO Заказ (дата, клиент) VALUES (?, ?)",
            (date, client),
        )
        conn.commit()
        order_id = cur.lastrowid
        _log_order(f"Заказ создан: клиент={client}, дата={date}, id={order_id}")
        return order_id
    finally:
        conn.close()


def add_order_item(order_id, product_id, size, quantity, price):
    """
    Добавляет позицию в состав заказа.

    :param order_id: id заказа
    :param product_id: id товара
    :param size: размер или «—»
    :param quantity: количество
    :param price: цена за единицу на момент заказа
    :return: id позиции
    """
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO Состав_заказа "
            "(заказ_id, товар_id, размер, количество, цена) "
            "VALUES (?, ?, ?, ?, ?)",
            (order_id, product_id, size, quantity, price),
        )
        conn.commit()
        item_id = cur.lastrowid
        _log_order(
            f"Позиция: заказ={order_id}, товар={product_id}, "
            f"размер={size}, кол-во={quantity}, цена={price}, id={item_id}"
        )
        return item_id
    finally:
        conn.close()


def create_order(client, items, date=None):
    """
    Создаёт заказ, пишет состав и уменьшает остатки в одной транзакции.

    Если не хватает товара или INSERT падает — rollback всего.

    :param client: ФИО клиента
    :param items: список (product_id, size, quantity, price)
    :param date: дата YYYY-MM-DD, по умолчанию сегодня
    :return: id заказа или None при ошибке
    """
    if date is None:
        date = datetime.now().strftime("%Y-%m-%d")
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO Заказ (дата, клиент) VALUES (?, ?)",
            (date, client),
        )
        order_id = cur.lastrowid
        for product_id, size, quantity, price in items:
            cur.execute(
                "SELECT количество FROM Товар WHERE id = ?",
                (product_id,),
            )
            row = cur.fetchone()
            if not row or row[0] is None or row[0] < quantity:
                raise ValueError(f"Недостаточно товара id={product_id}")
            cur.execute(
                "INSERT INTO Состав_заказа "
                "(заказ_id, товар_id, размер, количество, цена) "
                "VALUES (?, ?, ?, ?, ?)",
                (order_id, product_id, size, quantity, price),
            )
            cur.execute(
                "UPDATE Товар SET количество = количество - ? WHERE id = ?",
                (quantity, product_id),
            )
            _log_stock(f"Уменьшено: товар={product_id}, на={quantity}")
        conn.commit()
        _log_order(
            f"Заказ создан: клиент={client}, позиций={len(items)}, id={order_id}"
        )
        return order_id
    except Exception as error:
        conn.rollback()
        _log_order(f"Ошибка создания заказа: {error}")
        return None
    finally:
        conn.close()


def get_all_orders():
    """
    Возвращает список всех заказов.

    :return: список кортежей (id, дата, клиент), новые сверху
    """
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("SELECT id, дата, клиент FROM Заказ ORDER BY id DESC")
        return cur.fetchall()
    finally:
        conn.close()


def get_order_dates():
    """Уникальные даты заказов, новые сверху."""
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("SELECT DISTINCT дата FROM Заказ ORDER BY дата DESC")
        return [row[0] for row in cur.fetchall()]
    finally:
        conn.close()


def get_order_items(order_id):
    """
    Возвращает состав заказа с полной информацией.

    Производство для книг — автор, как на карточке товара.

    :param order_id: id заказа
    :return: список кортежей
             (id, название, производство, размер, количество, цена)
    """
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            """
            SELECT
                Состав_заказа.id,
                Товар.название,
                Товар.автор,
                Состав_заказа.размер,
                Состав_заказа.количество,
                Состав_заказа.цена
            FROM Состав_заказа
            JOIN Товар ON Состав_заказа.товар_id = Товар.id
            WHERE Состав_заказа.заказ_id = ?
            ORDER BY Состав_заказа.id
            """,
            (order_id,),
        )
        return cur.fetchall()
    finally:
        conn.close()


def get_order_total(order_id):
    """
    Возвращает итоговую сумму заказа.

    :param order_id: id заказа
    :return: сумма (float)
    """
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            """
            SELECT SUM(количество * цена)
            FROM Состав_заказа
            WHERE заказ_id = ?
            """,
            (order_id,),
        )
        row = cur.fetchone()
        return row[0] or 0.0
    finally:
        conn.close()


def get_orders_by_client(client):
    """Все заказы клиента."""
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            "SELECT id, дата, клиент FROM Заказ WHERE клиент = ? ORDER BY id",
            (client,),
        )
        return cur.fetchall()
    finally:
        conn.close()


def get_order_by_id(order_id):
    """
    Возвращает заказ по id.

    :param order_id: id заказа
    :return: кортеж (id, дата, клиент) или None
    """
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            "SELECT id, дата, клиент FROM Заказ WHERE id = ?",
            (order_id,),
        )
        return cur.fetchone()
    finally:
        conn.close()


def update_order_date(order_id, new_date):
    """
    Обновляет дату заказа.

    :param order_id: id заказа
    :param new_date: новая дата (YYYY-MM-DD)
    :return: True при успехе, False при ошибке
    """
    try:
        datetime.strptime(new_date, "%Y-%m-%d")
    except (TypeError, ValueError):
        _log_edit(f"Неверная дата заказа {order_id}: {new_date!r}")
        return False
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            "UPDATE Заказ SET дата = ? WHERE id = ?",
            (new_date, order_id),
        )
        if cur.rowcount == 0:
            conn.rollback()
            return False
        conn.commit()
        _log_edit(f"Дата заказа {order_id} изменена на {new_date}")
        return True
    except Exception as error:
        conn.rollback()
        _log_edit(f"Ошибка обновления даты: {error}")
        return False
    finally:
        conn.close()


def update_order_client(order_id, new_client):
    """Обновляет ФИО клиента в шапке заказа."""
    new_client = (new_client or "").strip()
    if not new_client:
        return False
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            "UPDATE Заказ SET клиент = ? WHERE id = ?",
            (new_client, order_id),
        )
        if cur.rowcount == 0:
            conn.rollback()
            return False
        conn.commit()
        _log_edit(f"Клиент заказа {order_id} изменён на {new_client}")
        return True
    except Exception as error:
        conn.rollback()
        _log_edit(f"Ошибка обновления клиента: {error}")
        return False
    finally:
        conn.close()


def delete_order_item(item_id):
    """
    Удаляет позицию из состава заказа и возвращает товар на склад.

    :param item_id: id позиции
    :return: True при успехе, False при ошибке
    """
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            "SELECT товар_id, количество FROM Состав_заказа WHERE id = ?",
            (item_id,),
        )
        row = cur.fetchone()
        if not row:
            return False
        product_id, quantity = row
        cur.execute("DELETE FROM Состав_заказа WHERE id = ?", (item_id,))
        cur.execute(
            "UPDATE Товар SET количество = количество + ? WHERE id = ?",
            (quantity, product_id),
        )
        conn.commit()
        _log_edit(
            f"Позиция {item_id} удалена, товар={product_id}, возврат={quantity}"
        )
        _log_stock(f"Возвращено: товар={product_id}, на={quantity}")
        return True
    except Exception as error:
        conn.rollback()
        _log_edit(f"Ошибка удаления позиции: {error}")
        return False
    finally:
        conn.close()


def update_order_item_quantity(item_id, new_qty):
    """
    Меняет количество позиции и корректирует остаток на складе.

    :param item_id: id позиции
    :param new_qty: новое количество, целое > 0
    :return: True при успехе, False при ошибке
    """
    try:
        new_qty = int(new_qty)
    except (TypeError, ValueError):
        return False
    if new_qty < 1:
        return False
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            "SELECT товар_id, количество FROM Состав_заказа WHERE id = ?",
            (item_id,),
        )
        row = cur.fetchone()
        if not row:
            return False
        product_id, old_qty = row
        diff = new_qty - old_qty
        if diff == 0:
            return True
        if diff > 0:
            cur.execute(
                "SELECT количество FROM Товар WHERE id = ?",
                (product_id,),
            )
            stock = cur.fetchone()
            if not stock or stock[0] is None or stock[0] < diff:
                raise ValueError(f"Недостаточно товара id={product_id}")
        cur.execute(
            "UPDATE Состав_заказа SET количество = ? WHERE id = ?",
            (new_qty, item_id),
        )
        cur.execute(
            "UPDATE Товар SET количество = количество - ? WHERE id = ?",
            (diff, product_id),
        )
        conn.commit()
        _log_edit(
            f"Количество позиции {item_id}: {old_qty} → {new_qty}"
        )
        _log_stock(
            f"Корректировка: товар={product_id}, на={-diff}"
        )
        return True
    except Exception as error:
        conn.rollback()
        _log_edit(f"Ошибка изменения количества: {error}")
        return False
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
        _log_stock(f"Установлено: товар={product_id}, количество={new_quantity}")
    finally:
        conn.close()


def decrease_product_quantity(product_id, quantity):
    """
    Уменьшает количество товара на складе.

    :param product_id: id товара
    :param quantity: на сколько уменьшить
    :return: True при успехе, False при ошибке
    """
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("SELECT количество FROM Товар WHERE id = ?", (product_id,))
        row = cur.fetchone()
        if not row or row[0] is None or row[0] < quantity:
            return False
        cur.execute(
            "UPDATE Товар SET количество = количество - ? WHERE id = ?",
            (quantity, product_id),
        )
        conn.commit()
        _log_stock(f"Уменьшено: товар={product_id}, на={quantity}")
        return True
    except Exception as error:
        conn.rollback()
        _log_stock(f"Ошибка обновления: {error}")
        return False
    finally:
        conn.close()


def restore_product_quantity(product_id, quantity):
    """Возвращает количество на склад, если заказ отменили."""
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            "UPDATE Товар SET количество = количество + ? WHERE id = ?",
            (quantity, product_id),
        )
        conn.commit()
        _log_stock(f"Возвращено: товар={product_id}, на={quantity}")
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
