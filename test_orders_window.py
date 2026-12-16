"""Проверка списка заказов для Менеджера. Живую базу не меняет."""

import sqlite3
import tempfile
import tkinter as tk
from pathlib import Path
from unittest.mock import patch

from config import DB_PATH
from main_catalog import CatalogWindow
from order_items_window import OrderItemsWindow
from order_manager import (
    get_all_orders,
    get_order_dates,
    get_order_items,
    get_order_total,
    get_product_quantity,
)
from orders_window import OrdersWindow
from resources import _image_cache

CLIENT_IVAN = "Иванов Иван Иванович"
CLIENT_ANNA = "Петрова Анна Сергеевна"


def _walk(widget):
    yield widget
    for child in widget.winfo_children():
        yield from _walk(child)


def _labels(widget, acc=None):
    if acc is None:
        acc = []
    if isinstance(widget, tk.Label):
        text = widget.cget("text")
        if text:
            acc.append(text)
    for child in widget.winfo_children():
        _labels(child, acc)
    return acc


def _buttons(widget, acc=None):
    if acc is None:
        acc = []
    if isinstance(widget, tk.Button):
        acc.append(widget.cget("text"))
    for child in widget.winfo_children():
        _buttons(child, acc)
    return acc


def _new_root():
    _image_cache.clear()
    root = tk.Tk()
    root.withdraw()
    return root


def _tree_values(tree):
    rows = []
    for row_id in tree.get_children():
        rows.append(tuple(tree.item(row_id)["values"]))
    return rows


def _live_counts():
    conn = sqlite3.connect(DB_PATH)
    n_orders = conn.execute("SELECT COUNT(*) FROM Заказ").fetchone()[0]
    n_items = conn.execute("SELECT COUNT(*) FROM Состав_заказа").fetchone()[0]
    conn.close()
    return n_orders, n_items


def test_get_all_orders_live():
    """Три сентябрьских заказа, новые сверху. Живую базу не трогает."""
    print("=" * 60)
    print("GET_ALL_ORDERS")
    print("=" * 60)
    orders = get_all_orders()
    dates = get_order_dates()
    items1 = get_order_items(1)
    checks = [
        ("три заказа", len(orders) == 3),
        ("новые сверху: 3, 2, 1", [row[0] for row in orders] == [3, 2, 1]),
        ("заказ 3 — 2026-09-25 Иванов", orders[0] == (3, "2026-09-25", CLIENT_IVAN)),
        ("заказ 2 — Петрова", orders[1] == (2, "2026-09-20", CLIENT_ANNA)),
        ("заказ 1 — 2026-09-15 Иванов", orders[2] == (1, "2026-09-15", CLIENT_IVAN)),
        ("даты уникальные DESC", dates == ["2026-09-25", "2026-09-20", "2026-09-15"]),
        ("состав 1: Война и мир", items1[0][1] == "Война и мир"),
        ("состав 1: производство — автор", items1[0][2] == "Толстой Л.Н."),
        ("состав 1: 2 шт. по 1500", items1[0][4] == 2 and items1[0][5] == 1500),
        ("сумма заказа 1 = 3000", get_order_total(1) == 3000),
        ("сумма заказа 2 = 1200", get_order_total(2) == 1200),
        ("сумма заказа 3 = 1000", get_order_total(3) == 1000),
    ]
    passed = 0
    for name, ok in checks:
        print(f"{'✅' if ok else '❌'} {name}")
        if ok:
            passed += 1
    print(f"Пройдено: {passed} / {len(checks)}")
    return passed == len(checks)


def test_orders_window_ui():
    """Таблица показывает дату и клиента, статистика считает сумму."""
    print("=" * 60)
    print("ОКНО СПИСКА ЗАКАЗОВ")
    print("=" * 60)
    root = _new_root()
    passed = 0
    try:
        win = OrdersWindow(root)
        root.update_idletasks()
        rows = _tree_values(win.tree)
        buttons = _buttons(win.window)
        texts = " | ".join(_labels(win.window))
        ids = [int(row[0]) for row in rows]
        clients = [row[2] for row in rows]
        checks = [
            ("три строки", len(rows) == 3),
            ("id DESC", ids == [3, 2, 1]),
            ("даты на месте", [row[1] for row in rows] == [
                "2026-09-25", "2026-09-20", "2026-09-15",
            ]),
            ("клиент Иванов в списке", CLIENT_IVAN in clients),
            ("клиент Петрова в списке", CLIENT_ANNA in clients),
            ("заголовок", "СПИСОК ЗАКАЗОВ" in texts),
            ("статистика 3 заказа / 5200", "Заказов: 3" in texts and "5200.00" in texts),
            ("кнопка состава", "Просмотр состава" in buttons),
            ("кнопка обновить", "Обновить" in buttons),
            ("кнопка назад", "Назад" in buttons),
            ("кнопка экспорт", "Экспорт" in buttons),
            ("двойной клик привязан", bool(win.tree.bind("<Double-1>"))),
        ]
    finally:
        root.destroy()

    for name, ok in checks:
        print(f"{'✅' if ok else '❌'} {name}")
        if ok:
            passed += 1
    print(f"Пройдено: {passed} / {len(checks)}")
    return passed == len(checks)


def test_open_items_and_back():
    """Двойной клик и кнопка открывают состав; пустой выбор — предупреждение."""
    print("=" * 60)
    print("СОСТАВ ЗАКАЗА")
    print("=" * 60)
    root = _new_root()
    passed = 0
    try:
        win = OrdersWindow(root)
        root.update_idletasks()
        with patch("orders_window.messagebox") as mb:
            win.on_order_select()
            empty_warn = mb.showwarning.called

        children = win.tree.get_children()
        win.tree.selection_set(children[-1])
        win.on_order_select()
        root.update_idletasks()

        items = getattr(win, "items_win", None)
        opened = items is not None
        if opened:
            form_window = items.window
            form_texts = " | ".join(_labels(form_window))
            form_rows = _tree_values(items.tree)
            form_buttons = _buttons(form_window)
            checks_form = [
                ("окно состава открылось", "№1" in form_window.title()),
                ("Война и мир в составе", any("Война и мир" in str(row) for row in form_rows)),
                ("производство — Толстой", any("Толстой" in str(row) for row in form_rows)),
                ("размер — для книги", any("—" in str(row) for row in form_rows)),
                ("2 шт. по 1500", any(
                    str(row[3]) in ("2", "2.0") and "1500" in str(row[4])
                    for row in form_rows
                ) if form_rows else False),
                ("итого 3000", "3000.00" in form_texts),
                ("кнопка назад в составе", "Назад" in form_buttons),
            ]
        else:
            checks_form = [("окно состава открылось", False)]

        # прямое окно состава заказа 2
        direct = OrderItemsWindow(root, 2)
        root.update_idletasks()
        direct_texts = " | ".join(_labels(direct.window))
        direct_rows = _tree_values(direct.tree)
        checks = [
            ("без выбора — предупреждение", empty_warn),
            ("состав открылся из списка", opened),
            *checks_form,
            ("заказ 2: Мастер и Маргарита", direct_rows and "Мастер и Маргарита" in str(direct_rows[0])),
            ("заказ 2: итого 1200", "1200.00" in direct_texts),
        ]
    finally:
        root.destroy()

    for name, ok in checks:
        print(f"{'✅' if ok else '❌'} {name}")
        if ok:
            passed += 1
    print(f"Пройдено: {passed} / {len(checks)}")
    return passed == len(checks)


def test_search_and_date_filter():
    """Поиск по клиенту и фильтр по дате сужают таблицу."""
    print("=" * 60)
    print("ПОИСК И ФИЛЬТР")
    print("=" * 60)
    root = _new_root()
    passed = 0
    try:
        win = OrdersWindow(root)
        root.update_idletasks()

        win.search_var.set("петрова")
        win.load_orders()
        anna_rows = _tree_values(win.tree)
        anna_stats = win.stats_label.cget("text")

        win.search_var.set("")
        win.date_var.set("2026-09-15")
        win.load_orders()
        date_rows = _tree_values(win.tree)
        date_stats = win.stats_label.cget("text")

        win.date_var.set("Все")
        win.load_orders()
        all_rows = _tree_values(win.tree)

        checks = [
            ("поиск Петрова — 1 строка", len(anna_rows) == 1),
            ("поиск нашёл Петрову", CLIENT_ANNA in str(anna_rows)),
            ("статистика поиска 1200", "Заказов: 1" in anna_stats and "1200.00" in anna_stats),
            ("дата 15 сентября — 1 заказ", len(date_rows) == 1 and int(date_rows[0][0]) == 1),
            ("статистика даты 3000", "3000.00" in date_stats),
            ("сброс — снова 3", len(all_rows) == 3),
        ]
    finally:
        root.destroy()

    for name, ok in checks:
        print(f"{'✅' if ok else '❌'} {name}")
        if ok:
            passed += 1
    print(f"Пройдено: {passed} / {len(checks)}")
    return passed == len(checks)


def test_catalog_orders_button():
    """В шапке каталога есть «Заказы», кнопка открывает список."""
    print("=" * 60)
    print("КНОПКА В КАТАЛОГЕ")
    print("=" * 60)
    from database import get_user_by_login

    _image_cache.clear()
    app = CatalogWindow(require_login=False)
    try:
        guest = "Заказы" not in _buttons(app.root)
        app.on_auth_success(get_user_by_login("manager1"))
        app.root.update_idletasks()
        has_btn = "Заказы" in _buttons(app.root)
        app.open_orders()
        app.root.update_idletasks()
        opened = any(
            isinstance(child, tk.Toplevel) for child in app.root.winfo_children()
        )
        ok = guest and has_btn and opened
    finally:
        app.root.destroy()
    print(f"{'✅' if guest else '❌'} без входа кнопки «Заказы» нет")
    print(f"{'✅' if has_btn else '❌'} у Менеджера кнопка «Заказы»")
    print(f"{'✅' if opened else '❌'} open_orders открывает окно")
    return ok


def test_export_csv():
    """Экспорт пишет CSV во временный файл, живую папку не засоряет."""
    print("=" * 60)
    print("ЭКСПОРТ CSV")
    print("=" * 60)
    root = _new_root()
    path = Path(tempfile.mkdtemp()) / "orders_export.csv"
    try:
        win = OrdersWindow(root)
        with patch("orders_window.messagebox") as mb:
            ok_export = win.export_orders(path)
            info = mb.showinfo.called
        text = path.read_text(encoding="utf-8")
        ok = (
            ok_export
            and info
            and text.startswith("ID;Дата;Клиент")
            and CLIENT_IVAN in text
            and CLIENT_ANNA in text
            and "2026-09-15" in text
        )
    finally:
        root.destroy()
        if path.exists():
            path.unlink()
        if path.parent.exists():
            try:
                path.parent.rmdir()
            except OSError:
                pass
    print(f"{'✅' if ok else '❌'} CSV с тремя заказами")
    return ok


def test_live_db_untouched():
    """После проверок в живой базе по-прежнему 3 заказа и Айболит 15."""
    print("=" * 60)
    print("ЖИВАЯ БАЗА")
    print("=" * 60)
    n_orders, n_items = _live_counts()
    qty7 = get_product_quantity(7)
    qty1 = get_product_quantity(1)
    ok = n_orders == 3 and n_items == 3 and qty7 == 15 and qty1 == 5
    print(f"{'✅' if n_orders == 3 else '❌'} заказов: {n_orders}")
    print(f"{'✅' if n_items == 3 else '❌'} позиций: {n_items}")
    print(f"{'✅' if qty7 == 15 else '❌'} Айболит: {qty7}")
    print(f"{'✅' if qty1 == 5 else '❌'} Война и мир: {qty1}")
    return ok


def main():
    ok = all([
        test_get_all_orders_live(),
        test_orders_window_ui(),
        test_open_items_and_back(),
        test_search_and_date_filter(),
        test_catalog_orders_button(),
        test_export_csv(),
        test_live_db_untouched(),
    ])
    print("=" * 60)
    if not ok:
        raise SystemExit(1)
    print("Все проверки списка заказов пройдены")


if __name__ == "__main__":
    main()
