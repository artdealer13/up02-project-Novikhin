"""Чтение товаров и пользователей (вариант 13 — книги)."""

import sqlite3
from pathlib import Path

from config import DB_PATH

_ROLES = ("Клиент", "Менеджер", "Администратор")

_CREATE_ROLE = """
CREATE TABLE IF NOT EXISTS Роль (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    название TEXT NOT NULL UNIQUE
)
"""

_CREATE_USER = """
CREATE TABLE IF NOT EXISTS Пользователь (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    фамилия TEXT NOT NULL,
    имя TEXT NOT NULL,
    отчество TEXT,
    логин TEXT NOT NULL UNIQUE,
    роль_id INTEGER NOT NULL,
    FOREIGN KEY (роль_id) REFERENCES Роль(id)
)
"""

_SEED_USERS = (
    ("Иванов", "Иван", "Иванович", "client1", "Клиент"),
    ("Петров", "Петр", "Петрович", "manager1", "Менеджер"),
    ("Сидоров", "Сидор", "Сидорович", "admin1", "Администратор"),
)


def get_connection():
    """Соединение с БД. Нет файла — ошибка, а не пустая база."""
    db_file = Path(DB_PATH)
    if not db_file.is_file():
        raise FileNotFoundError(f"Файл базы не найден: {db_file}")
    conn = sqlite3.connect(db_file)
    conn.execute("PRAGMA foreign_keys = ON")
    _ensure_auth_schema(conn)
    return conn


def _split_fio(fio):
    """Режет строку ФИО на фамилию, имя и отчество."""
    parts = (fio or "").split()
    last = parts[0] if parts else "—"
    first = parts[1] if len(parts) > 1 else "—"
    middle = " ".join(parts[2:]) if len(parts) > 2 else None
    return last, first, middle


def _ensure_auth_schema(conn):
    """
    Таблицы «Роль» и «Пользователь» по КИМ.

    Старая таблица (логин, фио, роль текстом) переносится: ФИО режется
    на поля, роль становится роль_id. Логины client1/manager1/admin1
    и уже лежащие клиенты заказов сохраняются.
    """
    cur = conn.cursor()
    cur.execute(_CREATE_ROLE)
    for name in _ROLES:
        cur.execute("INSERT OR IGNORE INTO Роль (название) VALUES (?)", (name,))
    tables = {
        row[0] for row in cur.execute(
            "SELECT name FROM sqlite_master WHERE type='table'"
        )
    }
    if "Пользователь" in tables:
        columns = {row[1] for row in cur.execute("PRAGMA table_info(Пользователь)")}
        if "роль" in columns and "роль_id" not in columns:
            old_rows = cur.execute(
                "SELECT id, логин, фио, роль FROM Пользователь"
            ).fetchall()
            role_ids = dict(cur.execute("SELECT название, id FROM Роль"))
            cur.execute("DROP TABLE IF EXISTS Пользователь_new")
            cur.execute(
                _CREATE_USER.replace(
                    "CREATE TABLE IF NOT EXISTS Пользователь",
                    "CREATE TABLE Пользователь_new",
                )
            )
            for user_id, login, fio, role in old_rows:
                last, first, middle = _split_fio(fio)
                role_id = role_ids.get(role) or role_ids["Клиент"]
                cur.execute(
                    "INSERT INTO Пользователь_new "
                    "(id, фамилия, имя, отчество, логин, роль_id) "
                    "VALUES (?, ?, ?, ?, ?, ?)",
                    (user_id, last, first, middle, login, role_id),
                )
            cur.execute("DROP TABLE Пользователь")
            cur.execute("ALTER TABLE Пользователь_new RENAME TO Пользователь")
            cur.execute("DELETE FROM sqlite_sequence WHERE name = 'Пользователь'")
            cur.execute(
                "INSERT INTO sqlite_sequence(name, seq) "
                "SELECT 'Пользователь', IFNULL(MAX(id), 0) FROM Пользователь"
            )
    else:
        cur.execute(_CREATE_USER)

    cur.execute("SELECT COUNT(*) FROM Пользователь")
    if cur.fetchone()[0] == 0:
        role_ids = dict(cur.execute("SELECT название, id FROM Роль"))
        for last, first, middle, login, role in _SEED_USERS:
            cur.execute(
                "INSERT INTO Пользователь "
                "(фамилия, имя, отчество, логин, роль_id) "
                "VALUES (?, ?, ?, ?, ?)",
                (last, first, middle, login, role_ids[role]),
            )
    conn.commit()


def get_all_products():
    """Возвращает строки таблицы «Товар» как кортежи, по id."""
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("SELECT * FROM Товар ORDER BY id")
        return cur.fetchall()
    finally:
        conn.close()


def get_user_by_login(login):
    """
    Ищет пользователя по логину.

    :param login: логин
    :return: кортеж (id, фамилия, имя, отчество, логин, роль) или None
    """
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            """
            SELECT Пользователь.id, Пользователь.фамилия,
                   Пользователь.имя, Пользователь.отчество,
                   Пользователь.логин, Роль.название
            FROM Пользователь
            JOIN Роль ON Пользователь.роль_id = Роль.id
            WHERE Пользователь.логин = ?
            """,
            (login,),
        )
        return cur.fetchone()
    finally:
        conn.close()


def get_all_users():
    """Все пользователи: id, фамилия, имя, отчество, логин, роль."""
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            """
            SELECT Пользователь.id, Пользователь.фамилия,
                   Пользователь.имя, Пользователь.отчество,
                   Пользователь.логин, Роль.название
            FROM Пользователь
            JOIN Роль ON Пользователь.роль_id = Роль.id
            ORDER BY Пользователь.id
            """
        )
        return cur.fetchall()
    finally:
        conn.close()

