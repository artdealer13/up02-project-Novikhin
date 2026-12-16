"""Проверка состава заказа (JOIN). Живую базу не меняет."""

import tempfile
from pathlib import Path
from unittest.mock import patch

from order_items_window import OrderItemsWindow
from order_manager import get_order_items, get_order_total, get_product_quantity
from test_orders_window import (
    _buttons,
    _labels,
    _live_counts,
    _new_root,
    _tree_values,
)


def test_join_full_items():
    """JOIN отдаёт название, автора-производство, размер, количество, цену."""
    print("=" * 60)
    print("JOIN GET_ORDER_ITEMS")
    print("=" * 60)
    items1 = get_order_items(1)
    items2 = get_order_items(2)
    items3 = get_order_items(3)
    empty = get_order_items(99999)
    checks = [
        ("заказ 1: одна позиция", len(items1) == 1),
        ("6 полей в кортеже", len(items1[0]) == 6),
        ("название", items1[0][1] == "Война и мир"),
        ("производство = автор", items1[0][2] == "Толстой Л.Н."),
        ("размер NULL у миграции", items1[0][3] is None),
        ("количество 2", items1[0][4] == 2),
        ("цена 1500", items1[0][5] == 1500),
        ("итого 3000", get_order_total(1) == 3000),
        ("заказ 2: Булгаков", items2[0][1] == "Мастер и Маргарита"
         and items2[0][2] == "Булгаков М.А."),
        ("заказ 3: Достоевский", items3[0][1] == "Преступление и наказание"
         and items3[0][2] == "Достоевский Ф.М."),
        ("пустой заказ — []", empty == []),
        ("пустой итог — 0", get_order_total(99999) == 0),
    ]
    passed = 0
    for name, ok in checks:
        print(f"{'✅' if ok else '❌'} {name}")
        if ok:
            passed += 1
    print(f"Пройдено: {passed} / {len(checks)}")
    return passed == len(checks)


def test_items_window_columns():
    """Шесть колонок, итого из get_order_total, кнопки Обновить и Назад."""
    print("=" * 60)
    print("ОКНО СОСТАВА")
    print("=" * 60)
    root = _new_root()
    passed = 0
    try:
        win = OrderItemsWindow(root, 1)
        root.update_idletasks()
        rows = _tree_values(win.tree)
        buttons = _buttons(win.window)
        texts = " | ".join(_labels(win.window))
        headings = [win.tree.heading(col)["text"] for col in win.tree["columns"]]
        checks = [
            ("7 колонок с №", list(win.tree["columns"]) == [
                "id", "name", "production", "size", "quantity", "price", "total",
            ]),
            ("заголовок Производство", "Производство" in headings),
            ("строка с Толстым", rows and "Толстой Л.Н." in str(rows[0])),
            ("Война и мир", rows and "Война и мир" in str(rows[0])),
            ("размер —", rows and "—" in str(rows[0][3])),
            ("кол-во 2", rows and str(rows[0][4]) in ("2", "2.0")),
            ("цена 1500", rows and "1500" in str(rows[0][5])),
            ("сумма позиции 3000", rows and "3000" in str(rows[0][6])),
            ("ИТОГО ПО ЗАКАЗУ", "ИТОГО ПО ЗАКАЗУ: 3000.00 руб." in texts),
            ("статистика позиций", "Позиций: 1" in texts),
            ("кнопка обновить", "Обновить" in buttons),
            ("кнопка назад", "Назад" in buttons),
            ("кнопка печать", "Печать" in buttons),
            ("кнопка экспорт", "Экспорт" in buttons),
        ]
        win.load_items()
        after = _tree_values(win.tree)
        checks.append(("обновить оставляет строку", after == rows))
    finally:
        root.destroy()

    for name, ok in checks:
        print(f"{'✅' if ok else '❌'} {name}")
        if ok:
            passed += 1
    print(f"Пройдено: {passed} / {len(checks)}")
    return passed == len(checks)


def test_empty_order_info():
    """Нет позиций — окно «Заказ пуст», сумма 0."""
    print("=" * 60)
    print("ПУСТОЙ ЗАКАЗ")
    print("=" * 60)
    root = _new_root()
    try:
        with patch("order_items_window.messagebox") as mb:
            win = OrderItemsWindow(root, 99999)
            root.update_idletasks()
            info = mb.showinfo.called
            total_text = win.total_label.cget("text")
            ok = info and "0.00" in total_text and len(win.tree.get_children()) == 0
    finally:
        root.destroy()
    print(f"{'✅' if ok else '❌'} сообщение и нулевое итого")
    return ok


def test_print_and_csv():
    """Печать и CSV пишут во временные файлы."""
    print("=" * 60)
    print("ПЕЧАТЬ И CSV")
    print("=" * 60)
    root = _new_root()
    folder = Path(tempfile.mkdtemp())
    txt_path = folder / "order_1.txt"
    csv_path = folder / "order_1.csv"
    passed = 0
    try:
        win = OrderItemsWindow(root, 1)
        with patch("order_items_window.messagebox") as mb:
            ok_txt = win.print_order(txt_path)
            ok_csv = win.export_order(csv_path)
            infos = mb.showinfo.call_count
        txt = txt_path.read_text(encoding="utf-8")
        csv_text = csv_path.read_text(encoding="utf-8")
        checks = [
            ("печать сохранила файл", ok_txt and txt_path.exists()),
            ("в тексте Война и мир", "Война и мир" in txt),
            ("в тексте Толстой", "Толстой" in txt),
            ("в тексте ИТОГО", "ИТОГО:" in txt and "3000" in txt),
            ("csv сохранился", ok_csv and csv_path.exists()),
            ("csv заголовок Производство", "Производство" in csv_text),
            ("csv строка заказа", "Война и мир" in csv_text and "Толстой" in csv_text),
            ("два окна успеха", infos >= 2),
        ]
    finally:
        root.destroy()
        for path in (txt_path, csv_path):
            if path.exists():
                path.unlink()
        try:
            folder.rmdir()
        except OSError:
            pass

    for name, ok in checks:
        print(f"{'✅' if ok else '❌'} {name}")
        if ok:
            passed += 1
    print(f"Пройдено: {passed} / {len(checks)}")
    return passed == len(checks)


def test_live_db_untouched():
    """Живая база после проверок состава та же."""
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
        test_join_full_items(),
        test_items_window_columns(),
        test_empty_order_info(),
        test_print_and_csv(),
        test_live_db_untouched(),
    ])
    print("=" * 60)
    if not ok:
        raise SystemExit(1)
    print("Все проверки состава заказа пройдены")


if __name__ == "__main__":
    main()
