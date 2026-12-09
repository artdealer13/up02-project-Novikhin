"""Тестирование подсветки #ff8080 при количестве ≤ 3."""

import tkinter as tk

import database as db
from catalog import IDX_NAME, IDX_QTY, _get_card_color, create_product_card
from styles import COLOR_HIGHLIGHT, COLOR_MAIN_BG


def _run_cases(title, test_cases):
    """Печатает набор проверок и возвращает успех."""
    print("=" * 70)
    print(title)
    print("=" * 70)
    passed = 0
    for qty, expected, comment in test_cases:
        result = _get_card_color(qty)
        status = "✅" if result == expected else "❌"
        if result == expected:
            passed += 1
        print(f"{status} qty={qty}: {result} (ожидалось {expected}) — {comment}")
    print("=" * 70)
    print(f"Пройдено: {passed} / {len(test_cases)}")
    return passed == len(test_cases)


def test_highlight():
    """Граница порога: 3 подсвечивается, 4 — уже нет."""
    test_cases = [
        (10, COLOR_MAIN_BG, "10 > 3 — нет подсветки"),
        (5, COLOR_MAIN_BG, "5 > 3 — нет подсветки"),
        (4, COLOR_MAIN_BG, "4 > 3 — нет подсветки"),
        (3, COLOR_HIGHLIGHT, "3 ≤ 3 — подсветка (граница)"),
        (2, COLOR_HIGHLIGHT, "2 ≤ 3 — подсветка"),
        (1, COLOR_HIGHLIGHT, "1 ≤ 3 — подсветка"),
        (0, COLOR_HIGHLIGHT, "0 ≤ 3 — подсветка"),
    ]
    return _run_cases("ТЕСТИРОВАНИЕ ПОДСВЕТКИ", test_cases)


def test_extra():
    """Домашнее задание: большое число, отрицательный остаток и граница ещё раз."""
    test_cases = [
        (1000, COLOR_MAIN_BG, "большое число — нет подсветки"),
        (-1, COLOR_HIGHLIGHT, "отрицательное количество тоже ≤ 3"),
        (3, COLOR_HIGHLIGHT, "граница 3 ещё раз"),
    ]
    return _run_cases("ДОПОЛНИТЕЛЬНЫЕ ТЕСТЫ", test_cases)


def test_hex():
    """Константа подсветки совпадает с точным кодом из КИМ."""
    ok = COLOR_HIGHLIGHT == "#ff8080" and COLOR_MAIN_BG == "#FFFFFF"
    print("✅ HEX #ff8080 и #FFFFFF" if ok else "❌ Неточный HEX")
    return ok


def test_database():
    """Сверяет подсветку с остатками книг. Поле количества — итог, размеров нет."""
    products = db.get_all_products()
    print("=" * 70)
    print("ПРОВЕРКА ПО БАЗЕ")
    print("=" * 70)
    errors = 0
    highlighted = 0
    plain = 0
    for product in products:
        qty = product[IDX_QTY]
        if qty is None:
            qty = 0
        expected = COLOR_HIGHLIGHT if qty <= 3 else COLOR_MAIN_BG
        result = _get_card_color(qty)
        status = "✅" if result == expected else "❌"
        if result != expected:
            errors += 1
        if result == COLOR_HIGHLIGHT:
            highlighted += 1
            mark = "подсветка"
        else:
            plain += 1
            mark = "без подсветки"
        print(f"{status} {product[IDX_NAME]}: {qty} → {result} ({mark})")
    print(f"Подсвечено: {highlighted} | Без подсветки: {plain}")
    print("=" * 70)
    return errors == 0 and highlighted == 2 and plain == 5


def _backgrounds(widget):
    """Собирает фон виджета и всех вложенных элементов."""
    colors = []
    try:
        colors.append(str(widget.cget("bg")).lower())
    except tk.TclError:
        pass
    for child in widget.winfo_children():
        colors.extend(_backgrounds(child))
    return colors


def test_card_background():
    """Фон карточки, рамки картинки, текста и меток — один цвет."""
    root = tk.Tk()
    root.withdraw()
    holder = tk.Frame(root)
    cases = (
        (2, COLOR_HIGHLIGHT, "qty=2"),
        (3, COLOR_HIGHLIGHT, "qty=3 граница"),
        (4, COLOR_MAIN_BG, "qty=4"),
        (5, COLOR_MAIN_BG, "qty=5 «мало», но без подсветки"),
    )
    ok = True
    for qty, expected, comment in cases:
        create_product_card(
            holder, (1, "Роман", "Автор", "Книга", 100, qty, "")
        )
        card = holder.winfo_children()[-2]
        colors = _backgrounds(card)
        same = colors and all(color == expected.lower() for color in colors)
        status = "✅" if same else "❌"
        if not same:
            ok = False
        print(f"{status} {comment}: {len(colors)} элементов, фон {expected}")
    root.destroy()
    return ok


if __name__ == "__main__":
    ok = all([
        test_highlight(),
        test_extra(),
        test_hex(),
        test_database(),
        test_card_background(),
    ])
    if not ok:
        raise SystemExit(1)
