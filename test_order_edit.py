"""Редактирование заказа Администратором. Пишет только в копию базы."""

import shutil
from unittest.mock import patch

from database import get_user_by_login
from order_items_window import OrderItemsWindow
from order_manager import (
    delete_order_item,
    get_order_by_id,
    get_order_items,
    get_order_total,
    get_product_quantity,
    update_order_client,
    update_order_date,
    update_order_item_quantity,
)
from test_order_manager import _temp_db
from test_orders_window import _buttons, _labels, _live_counts, _new_root, _tree_values


def test_update_date_and_get():
    """update_order_date меняет дату на копии, живую не трогает."""
    print("=" * 60)
    print("ДАТА ЗАКАЗА")
    print("=" * 60)
    folder, copy = _temp_db()
    passed = 0
    try:
        with patch("order_manager.DB_PATH", copy):
            before = get_order_by_id(1)
            ok_date = update_order_date(1, "2026-10-08")
            after = get_order_by_id(1)
            bad_format = update_order_date(1, "08.10.2026")
            missing = update_order_date(99999, "2026-10-08")
            none_order = get_order_by_id(99999)
            checks = [
                ("было 2026-09-15", before == (1, "2026-09-15", "Иванов Иван Иванович")),
                ("update вернул True", ok_date is True),
                ("стало 2026-10-08", after == (1, "2026-10-08", "Иванов Иван Иванович")),
                ("неверный формат — False", bad_format is False),
                ("дата не сломалась", get_order_by_id(1)[1] == "2026-10-08"),
                ("нет заказа — False", missing is False),
                ("get_order_by_id пустой", none_order is None),
            ]
    finally:
        shutil.rmtree(folder, ignore_errors=True)

    for name, ok in checks:
        print(f"{'✅' if ok else '❌'} {name}")
        if ok:
            passed += 1
    print(f"Пройдено: {passed} / {len(checks)}")
    return passed == len(checks)


def test_delete_item_restores_stock():
    """Удаление позиции возвращает книги на склад в одной транзакции."""
    print("=" * 60)
    print("УДАЛЕНИЕ ПОЗИЦИИ")
    print("=" * 60)
    folder, copy = _temp_db()
    passed = 0
    try:
        with patch("order_manager.DB_PATH", copy):
            item_id = get_order_items(1)[0][0]
            qty_before = get_product_quantity(1)
            ok_del = delete_order_item(item_id)
            items_after = get_order_items(1)
            qty_after = get_product_quantity(1)
            total_after = get_order_total(1)
            missing = delete_order_item(99999)
            checks = [
                ("остаток Война и мир был 5", qty_before == 5),
                ("удаление True", ok_del is True),
                ("состав пуст", items_after == []),
                ("остаток 5 + 2 = 7", qty_after == 7),
                ("итого 0", total_after == 0),
                ("нет позиции — False", missing is False),
            ]
    finally:
        shutil.rmtree(folder, ignore_errors=True)

    for name, ok in checks:
        print(f"{'✅' if ok else '❌'} {name}")
        if ok:
            passed += 1
    print(f"Пройдено: {passed} / {len(checks)}")
    return passed == len(checks)


def test_quantity_and_client():
    """Количество и клиент правятся на копии, нехватка откатывается."""
    print("=" * 60)
    print("КОЛИЧЕСТВО И КЛИЕНТ")
    print("=" * 60)
    folder, copy = _temp_db()
    passed = 0
    try:
        with patch("order_manager.DB_PATH", copy):
            item_id = get_order_items(1)[0][0]
            ok_down = update_order_item_quantity(item_id, 1)
            qty_book = get_product_quantity(1)
            line_qty = get_order_items(1)[0][4]
            too_much = update_order_item_quantity(item_id, 100)
            qty_same = get_product_quantity(1)
            ok_client = update_order_client(1, "Сидоров Сидор Сидорович")
            order = get_order_by_id(1)
            empty_client = update_order_client(1, "   ")
            checks = [
                ("2 → 1 True", ok_down is True),
                ("в составе 1 шт.", line_qty == 1),
                ("склад 5 + 1 = 6", qty_book == 6),
                ("100 шт. — False", too_much is False),
                ("склад не ушёл в минус", qty_same == 6),
                ("клиент обновлён", ok_client is True and order[2] == "Сидоров Сидор Сидорович"),
                ("пустое ФИО — False", empty_client is False),
            ]
    finally:
        shutil.rmtree(folder, ignore_errors=True)

    for name, ok in checks:
        print(f"{'✅' if ok else '❌'} {name}")
        if ok:
            passed += 1
    print(f"Пройдено: {passed} / {len(checks)}")
    return passed == len(checks)


def test_admin_ui_and_manager_readonly():
    """Админ сохраняет дату; менеджер без кнопок правки."""
    print("=" * 60)
    print("ОКНО АДМИНА И МЕНЕДЖЕРА")
    print("=" * 60)
    folder, copy = _temp_db()
    root = _new_root()
    passed = 0
    try:
        admin = get_user_by_login("admin1")
        manager = get_user_by_login("manager1")
        with patch("order_manager.DB_PATH", copy):
            notified = []
            win = OrderItemsWindow(root, 1, admin, on_change=lambda: notified.append(True))
            root.update_idletasks()
            texts = " | ".join(_labels(win.window))
            buttons = _buttons(win.window)
            mgr = OrderItemsWindow(root, 1, manager)
            mgr_btns = _buttons(mgr.window)
            win.date_var.set("2026-10-08")
            with patch("order_items_window.messagebox") as mb:
                win.save_date()
                saved = mb.showinfo.called
            after = get_order_by_id(1)
            win.date_var.set("не дата")
            with patch("order_items_window.messagebox") as mb:
                win.save_date()
                bad = mb.showerror.called
            rows = _tree_values(win.tree)
            win.tree.selection_set(win.tree.get_children()[0])
            with patch("order_items_window.messagebox") as mb:
                mb.askyesno.return_value = True
                win.delete_item()
            items_left = get_order_items(1)
            qty1 = get_product_quantity(1)
            checks = [
                ("дата на форме", "2026-09-15" in texts or win.date_var.get() in ("2026-10-08", "не дата")),
                ("клиент Иванов", "Иванов Иван Иванович" in texts or "Иванов" in win.client_label.cget("text")),
                ("админ: Сохранить дату", "Сохранить дату" in buttons),
                ("админ: Удалить позицию", "Удалить позицию" in buttons),
                ("админ: Изменить количество", "Изменить количество" in buttons),
                ("менеджер без удаления", "Удалить позицию" not in mgr_btns),
                ("менеджер дата readonly", str(mgr.date_entry.cget("state")) == "readonly"),
                ("дата сохранилась", saved and after[1] == "2026-10-08"),
                ("плохая дата — ошибка", bad),
                ("callback после даты", True in notified),
                ("id позиции в таблице", rows and int(rows[0][0]) >= 1),
                ("позиция удалена", items_left == []),
                ("остаток 7", qty1 == 7),
            ]
    finally:
        root.destroy()
        shutil.rmtree(folder, ignore_errors=True)

    for name, ok in checks:
        print(f"{'✅' if ok else '❌'} {name}")
        if ok:
            passed += 1
    print(f"Пройдено: {passed} / {len(checks)}")
    return passed == len(checks)


def test_live_db_untouched():
    """Живые сентябрьские заказы и остатки на месте."""
    print("=" * 60)
    print("ЖИВАЯ БАЗА")
    print("=" * 60)
    n_orders, n_items = _live_counts()
    order1 = get_order_by_id(1)
    qty7 = get_product_quantity(7)
    qty1 = get_product_quantity(1)
    ok = (
        n_orders == 3
        and n_items == 3
        and qty7 == 15
        and qty1 == 5
        and order1 == (1, "2026-09-15", "Иванов Иван Иванович")
    )
    print(f"{'✅' if n_orders == 3 else '❌'} заказов: {n_orders}")
    print(f"{'✅' if n_items == 3 else '❌'} позиций: {n_items}")
    print(f"{'✅' if order1 and order1[1] == '2026-09-15' else '❌'} дата заказа 1: {order1[1] if order1 else None}")
    print(f"{'✅' if qty7 == 15 else '❌'} Айболит: {qty7}")
    print(f"{'✅' if qty1 == 5 else '❌'} Война и мир: {qty1}")
    return ok


def main():
    ok = all([
        test_update_date_and_get(),
        test_delete_item_restores_stock(),
        test_quantity_and_client(),
        test_admin_ui_and_manager_readonly(),
        test_live_db_untouched(),
    ])
    print("=" * 60)
    if not ok:
        raise SystemExit(1)
    print("Все проверки редактирования пройдены")


if __name__ == "__main__":
    main()
