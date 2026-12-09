"""Тестирование индикатора «много/мало» (порог 5)."""

import tkinter as tk

import database as db
from catalog import IDX_NAME, IDX_QTY, _indicator, count_indicators, create_product_card


def _run_cases(title, test_cases):
    """Печатает набор проверок и возвращает успех."""
    print("=" * 60)
    print(title)
    print("=" * 60)
    passed = 0
    for qty, expected, comment in test_cases:
        result = _indicator(qty)
        status = "✅" if result == expected else "❌"
        if result == expected:
            passed += 1
        print(f"{status} qty={qty}: {result} (ожидалось {expected}) — {comment}")
    print("=" * 60)
    print(f"Пройдено: {passed} / {len(test_cases)}")
    return passed == len(test_cases)


def test_indicator():
    """Границы порога: 6 — ещё «много», 5 — уже «мало»."""
    test_cases = [
        (10, "много", "10 > 5"),
        (6, "много", "6 > 5 (граница)"),
        (5, "мало", "5 ≤ 5 (граница)"),
        (4, "мало", "4 ≤ 5"),
        (1, "мало", "минимальное > 0"),
        (0, "мало", "0 ≤ 5"),
        (100, "много", "большое число"),
        (-1, "мало", "отрицательное (крайний случай)"),
    ]
    return _run_cases("ТЕСТИРОВАНИЕ ИНДИКАТОРА", test_cases)


def test_extra():
    """Домашнее задание: ещё 5 значений, включая отрицательный остаток."""
    test_cases = [
        (1000, "много", "большое число"),
        (50, "много", "среднее значение"),
        (5, "мало", "граница 5 ещё раз"),
        (6, "много", "граница 6 ещё раз"),
        (-1, "мало", "отрицательное количество тоже «мало»"),
    ]
    return _run_cases("ДОПОЛНИТЕЛЬНЫЕ ТЕСТЫ", test_cases)


def test_invalid():
    """Некорректные данные не роняют индикатор."""
    test_cases = [
        (None, "мало", "None считается нулём"),
        ("10", "много", "строка вместо числа"),
        (0.5, "мало", "дробное число меньше порога"),
    ]
    return _run_cases("НЕКОРРЕКТНЫЕ ДАННЫЕ", test_cases)


def test_database():
    """Сверяет индикатор с реальными остатками книг."""
    products = db.get_all_products()
    print("=" * 60)
    print("ПРОВЕРКА ПО БАЗЕ")
    print("=" * 60)
    errors = 0
    for product in products:
        qty = product[IDX_QTY]
        expected = "много" if qty > 5 else "мало"
        result = _indicator(qty)
        status = "✅" if result == expected else "❌"
        if result != expected:
            errors += 1
        print(f"{status} {product[IDX_NAME]}: {qty} → {result}")
    many, few = count_indicators(products)
    print(f"Много: {many} | Мало: {few}")
    print("=" * 60)
    return errors == 0 and many == 4 and few == 3


def test_style():
    """Строка индикатора рисуется шрифтом Calibri на фоне карточки."""
    root = tk.Tk()
    root.withdraw()
    holder = tk.Frame(root)
    create_product_card(holder, (1, "Роман", "Автор", "Книга", 100, 10, ""))
    card = next(
        widget for widget in holder.winfo_children()
        if isinstance(widget, tk.Frame) and str(widget.cget("relief")) == "solid"
    )
    label = None
    for frame in card.winfo_children():
        for widget in frame.winfo_children():
            if isinstance(widget, tk.Label) and "Количество:" in str(widget.cget("text")):
                label = widget
    ok = (
        label is not None
        and "много (10)" in label.cget("text")
        and "Calibri" in str(label.cget("font"))
        and str(label.cget("bg")).lower() == str(card.cget("bg")).lower()
    )
    print("✅ Оформление Calibri, фон карточки" if ok else "❌ Оформление индикатора")
    root.destroy()
    return ok


if __name__ == "__main__":
    ok = all([
        test_indicator(),
        test_extra(),
        test_invalid(),
        test_database(),
        test_style(),
    ])
    if not ok:
        raise SystemExit(1)
