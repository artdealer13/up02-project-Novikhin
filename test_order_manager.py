"""Проверка интеграции каталог → заказ. Пишет только в копию базы."""

import shutil
import sqlite3
import tempfile
import tkinter as tk
from datetime import datetime
from pathlib import Path
from unittest.mock import patch

from config import DB_PATH
from db_products import get_product_sizes
from error_handler import validate_positive_int
from order_manager import (
    add_order_item,
    add_order_to_db,
    create_order,
    decrease_product_quantity,
    get_last_order_id,
    get_order_items,
    get_order_total,
    get_product_quantity,
    restore_product_quantity,
    update_product_quantity,
)
from resources import _image_cache
from view_form import ViewForm

# Айболит: id=7, остаток 15 — не граничный товар каталога
BOOK7 = (7, "Сказка", "Чуковский К.", "Айболит", 500, 15, "")
CLIENT = "Иванов Иван Иванович"


def _temp_db():
    folder = Path(tempfile.mkdtemp())
    copy = folder / "db_variant_13.db"
    shutil.copy2(DB_PATH, copy)
    return folder, copy


def test_order_functions():
    """INSERT, lastrowid, UPDATE количества на копии базы."""
    folder, copy = _temp_db()
    print("=" * 60)
    print("ФУНКЦИИ ORDER_MANAGER")
    print("=" * 60)
    passed = 0
    checks = []
    try:
        with patch("order_manager.DB_PATH", copy):
            before_id = get_last_order_id()
            before_qty = get_product_quantity(7)
            order_id = add_order_to_db(CLIENT)
            item_id = add_order_item(order_id, 7, "—", 1, 500)
            after_id = get_last_order_id()
            update_product_quantity(7, before_qty - 1)
            after_qty = get_product_quantity(7)
            conn = sqlite3.connect(copy)
            saved_date = conn.execute(
                "SELECT дата FROM Заказ WHERE id = ?", (order_id,)
            ).fetchone()[0]
            cols = [row[1] for row in conn.execute("PRAGMA table_info(Заказ)")]
            item = conn.execute(
                "SELECT товар_id, количество, цена FROM Состав_заказа "
                "WHERE заказ_id = ?",
                (order_id,),
            ).fetchone()
            conn.close()
            today = datetime.now().strftime("%Y-%m-%d")
            checks = [
                ("исходный MAX(id) = 3", before_id == 3),
                ("lastrowid вернул id заказа", order_id == 4),
                ("get_last_order_id после INSERT", after_id == 4),
                ("остаток Айболита был 15", before_qty == 15),
                ("остаток стал 14", after_qty == 14),
                ("дата заказа YYYY-MM-DD сегодня", saved_date == today),
                ("в шапке Заказ нет товар_id", "товар_id" not in cols),
                ("позиция в составе", item == (7, 1, 500) and item_id),
            ]
    finally:
        shutil.rmtree(folder, ignore_errors=True)

    for name, ok in checks:
        print(f"{'✅' if ok else '❌'} {name}")
        if ok:
            passed += 1
    print(f"Пройдено: {passed} / {len(checks)}")
    return passed == len(checks)


def test_missing_db():
    """Нет файла — FileNotFoundError, пустой sqlite не создаётся."""
    print("=" * 60)
    print("НЕТ ФАЙЛА БД")
    print("=" * 60)
    missing = Path(tempfile.mkdtemp()) / "no.db"
    with patch("order_manager.DB_PATH", missing):
        try:
            get_product_quantity(1)
        except FileNotFoundError:
            print("✅ FileNotFoundError")
            return True
        except Exception as error:
            print(f"❌ другое исключение: {error}")
            return False
    print("❌ исключения не было")
    return False


def test_form_saves_order():
    """Кнопка формы пишет заказ и уменьшает остаток. Живую базу не трогает."""
    folder, copy = _temp_db()
    _image_cache.clear()
    root = tk.Tk()
    root.withdraw()
    refreshed = []
    print("=" * 60)
    print("ФОРМА СОХРАНЯЕТ ЗАКАЗ")
    print("=" * 60)
    passed = 0
    try:
        with patch("order_manager.DB_PATH", copy):
            form = ViewForm(
                root, BOOK7,
                on_add_to_order=lambda *args, **kwargs: refreshed.append(True),
            )
            form.qty_var.set("2")
            with patch("view_form.messagebox") as mb:
                form.add_to_order()
                ok_info = mb.showinfo.called
            qty = get_product_quantity(7)
            last_id = get_last_order_id()
            checks = [
                ("окно «Заказ оформлен»", ok_info),
                ("остаток 15 − 2 = 13", qty == 13),
                ("id заказа 4", last_id == 4),
                ("каталог получил callback", refreshed == [True]),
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


def test_not_enough_stock():
    """Заказ больше остатка не пишется."""
    folder, copy = _temp_db()
    _image_cache.clear()
    root = tk.Tk()
    root.withdraw()
    print("=" * 60)
    print("НЕ ХВАТАЕТ ОСТАТКА")
    print("=" * 60)
    try:
        with patch("order_manager.DB_PATH", copy):
            form = ViewForm(root, BOOK7)
            form.qty_var.set("100")
            with patch("view_form.messagebox") as mb:
                form.add_to_order()
                warned = mb.showwarning.called
            qty = get_product_quantity(7)
            last_id = get_last_order_id()
            ok = warned and qty == 15 and last_id == 3
    finally:
        root.destroy()
        shutil.rmtree(folder, ignore_errors=True)
    print(f"{'✅' if ok else '❌'} предупреждение, база без изменений")
    return ok


def test_refresh_catalog():
    """Пересборка карточек не меняет их число."""
    from main_catalog import CatalogWindow

    print("=" * 60)
    print("ОБНОВЛЕНИЕ КАТАЛОГА")
    print("=" * 60)
    _image_cache.clear()
    app = CatalogWindow(require_login=False)
    before = len(app.catalog_frame.winfo_children())
    app.refresh_catalog()
    after = len(app.catalog_frame.winfo_children())
    app.root.destroy()
    ok = before == after and before >= 7
    print(f"{'✅' if ok else '❌'} карточек до и после: {before} → {after}")
    return ok


def test_qty_validation():
    """Поле количества по-прежнему принимает только целое > 0."""
    ok, _ = validate_positive_int("1", "Количество")
    bad, _ = validate_positive_int("0", "Количество")
    print("=" * 60)
    print("КОЛИЧЕСТВО")
    print("=" * 60)
    print(f"{'✅' if ok and not bad else '❌'} 1 проходит, 0 нет")
    return ok and not bad


def test_input_errors():
    """abc, −5 и 999 не пишут заказ."""
    folder, copy = _temp_db()
    _image_cache.clear()
    root = tk.Tk()
    root.withdraw()
    print("=" * 60)
    print("ОШИБКИ ВВОДА")
    print("=" * 60)
    passed = 0
    try:
        with patch("order_manager.DB_PATH", copy):
            form = ViewForm(root, BOOK7)
            cases = [("abc", True), ("-5", True), ("999", True), ("2", False)]
            results = []
            for value, should_warn in cases:
                form.qty_var.set(value)
                with patch("view_form.messagebox") as mb:
                    form.add_to_order()
                    warned = mb.showwarning.called
                last_id = get_last_order_id()
                if should_warn:
                    good = warned and last_id == 3
                else:
                    good = mb.showinfo.called and last_id == 4
                results.append((value, good))
                # после «2» форма закрылась — дальше не проверяем
                if not should_warn:
                    break
    finally:
        root.destroy()
        shutil.rmtree(folder, ignore_errors=True)

    for value, good in results:
        print(f"{'✅' if good else '❌'} ввод {value!r}")
        if good:
            passed += 1
    print(f"Пройдено: {passed} / {len(results)}")
    return passed == len(results) and len(results) == 4


def test_create_order_multi():
    """Один заказ — две позиции, сумма и rollback."""
    folder, copy = _temp_db()
    print("=" * 60)
    print("СОСТАВ ЗАКАЗА")
    print("=" * 60)
    passed = 0
    try:
        with patch("order_manager.DB_PATH", copy):
            items = [(4, "—", 1, 800), (7, "—", 2, 500)]
            order_id = create_order(CLIENT, items)
            lines = get_order_items(order_id)
            total = get_order_total(order_id)
            qty4 = get_product_quantity(4)
            qty7 = get_product_quantity(7)
            last_before_fail = get_last_order_id()
            failed = create_order(CLIENT, [(7, "—", 1, 500), (99999, "—", 1, 1)])
            last_after_fail = get_last_order_id()
            qty7_after_fail = get_product_quantity(7)
            checks = [
                ("create_order вернул id", order_id == 4),
                ("две позиции", len(lines) == 2),
                ("сумма 800 + 2×500 = 1800", total == 1800),
                ("названия книг в составе", lines[0][1] == "Евгений Онегин" and lines[1][1] == "Айболит"),
                ("Онегин 10 − 1 = 9", qty4 == 9),
                ("Айболит 15 − 2 = 13", qty7 == 13),
                ("битый товар_id → None", failed is None),
                ("rollback не оставил шапку", last_after_fail == last_before_fail),
                ("rollback вернул остаток Айболита", qty7_after_fail == 13),
            ]
    finally:
        shutil.rmtree(folder, ignore_errors=True)

    for name, ok in checks:
        print(f"{'✅' if ok else '❌'} {name}")
        if ok:
            passed += 1
    print(f"Пройдено: {passed} / {len(checks)}")
    return passed == len(checks)


def test_migrated_old_orders():
    """Три сентябрьских заказа переехали в состав."""
    folder, copy = _temp_db()
    print("=" * 60)
    print("МИГРАЦИЯ СТАРЫХ ЗАКАЗОВ")
    print("=" * 60)
    try:
        with patch("order_manager.DB_PATH", copy):
            from order_manager import get_connection
            conn = get_connection()
            n_orders = conn.execute("SELECT COUNT(*) FROM Заказ").fetchone()[0]
            n_items = conn.execute("SELECT COUNT(*) FROM Состав_заказа").fetchone()[0]
            war = conn.execute(
                "SELECT количество, цена FROM Состав_заказа WHERE заказ_id = 1"
            ).fetchone()
            conn.close()
            ok = n_orders == 3 and n_items == 3 and war == (2, 1500)
    finally:
        shutil.rmtree(folder, ignore_errors=True)
    print(f"{'✅' if ok else '❌'} 3 заказа, 3 позиции, Война и мир 2×1500")
    return ok


def test_decrease_and_stock_guard():
    """decrease_product_quantity и откат, если второй позиции не хватает."""
    folder, copy = _temp_db()
    print("=" * 60)
    print("ОСТАТКИ В ТРАНЗАКЦИИ")
    print("=" * 60)
    passed = 0
    try:
        with patch("order_manager.DB_PATH", copy):
            ok_dec = decrease_product_quantity(7, 2)
            qty_after = get_product_quantity(7)
            restore_product_quantity(7, 2)
            qty_restored = get_product_quantity(7)
            too_much = decrease_product_quantity(7, 100)
            qty_same = get_product_quantity(7)
            last_before = get_last_order_id()
            failed = create_order(
                CLIENT,
                [(7, "—", 1, 500), (6, "—", 100, 1800)],
            )
            last_after = get_last_order_id()
            checks = [
                ("decrease 2 → True", ok_dec is True),
                ("15 − 2 = 13", qty_after == 13),
                ("restore вернул 15", qty_restored == 15),
                ("decrease 100 → False", too_much is False),
                ("остаток не ушёл в минус", qty_same == 15),
                ("мало товара → None", failed is None),
                ("заказ не создан", last_after == last_before),
                ("Айболит снова 15", get_product_quantity(7) == 15),
                ("Происхождение видов 2", get_product_quantity(6) == 2),
            ]
    finally:
        shutil.rmtree(folder, ignore_errors=True)

    for name, ok in checks:
        print(f"{'✅' if ok else '❌'} {name}")
        if ok:
            passed += 1
    print(f"Пройдено: {passed} / {len(checks)}")
    return passed == len(checks)


def test_no_book_sizes():
    """У книг нет размерного ряда."""
    print("=" * 60)
    print("РАЗМЕРЫ КНИГ")
    print("=" * 60)
    sizes = get_product_sizes(1)
    ok = sizes == []
    print(f"{'✅' if ok else '❌'} get_product_sizes(1) = {sizes!r}")
    return ok


def main():
    ok = all([
        test_order_functions(),
        test_missing_db(),
        test_form_saves_order(),
        test_not_enough_stock(),
        test_refresh_catalog(),
        test_qty_validation(),
        test_input_errors(),
        test_create_order_multi(),
        test_decrease_and_stock_guard(),
        test_migrated_old_orders(),
        test_no_book_sizes(),
    ])
    print("=" * 60)
    today = datetime.now().strftime("%Y-%m-%d")
    print(f"Дата заказа в INSERT: {today}")
    if not ok:
        raise SystemExit(1)
    print("Все проверки заказа пройдены")


if __name__ == "__main__":
    main()
