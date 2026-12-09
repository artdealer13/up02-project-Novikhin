"""Тестирование алгоритма скидки (вариант 13 — книги)."""

from datetime import datetime

from discount import calculate_price_with_discount, get_previous_month_range


def print_test_report(passed, total):
    """Краткий отчёт по всем прогнанным тестам."""
    result = "✅ УСПЕХ" if passed == total else "❌ ЕСТЬ ОШИБКИ"
    print("=" * 40)
    print("ОТЧЁТ О ТЕСТИРОВАНИИ")
    print(f"Пройдено: {passed} / {total}")
    print(f"Результат: {result}")
    print("=" * 40)


def _run_cases(title, test_cases):
    """Печатает набор тестов и возвращает (пройдено, всего)."""
    print("=" * 70)
    print(title)
    print("=" * 70)
    passed = 0
    for product_id, price, date, expected, comment in test_cases:
        result = calculate_price_with_discount(product_id, price, date)
        status = "✅" if result == expected else "❌"
        if result == expected:
            passed += 1
        print(
            f"{status} Товар {product_id} на {date.date()}: {price} → {result} "
            f"(ожидалось {expected}) — {comment}"
        )
    print("=" * 70)
    print(f"Пройдено: {passed} / {len(test_cases)}")
    return passed, len(test_cases)


def run_tests():
    """Базовые проверки и три новых случая из пары 6."""
    date = datetime(2026, 10, 15)
    start, end = get_previous_month_range(date)
    print(f"Дата расчёта: {date.date()}, предыдущий месяц: {start} — {end}")

    # Цены из таблицы «Товар». В сентябре заказы есть только у книг 1, 2 и 3.
    test_cases = [
        (1, 1500, date, 1500, "Война и мир — заказ 15.09, скидки нет"),
        (2, 1200, date, 1200, "Мастер и Маргарита — заказ 20.09, скидки нет"),
        (3, 1000, date, 1000, "Преступление и наказание — заказ 25.09, скидки нет"),
        (4, 800, date, 600, "Евгений Онегин — заказов нет → 25%"),
        (5, 2000, date, 1500, "Властелин колец — заказов нет → 25%"),
        # Новые тесты: другой месяц и граница сентября
        (2, 1200, datetime(2026, 11, 15), 900, "15.11: в октябре заказа не было → скидка"),
        (1, 1500, datetime(2026, 11, 15), 1125, "15.11: заказ был в сентябре, не в октябре"),
        (4, 800, datetime(2026, 9, 1), 600, "1 сентября: предыдущий месяц — август, заказов нет"),
    ]
    return _run_cases("РАСШИРЕННОЕ ТЕСТИРОВАНИЕ АЛГОРИТМА СКИДКИ", test_cases)


def run_extra_tests():
    """Тесты прошлого занятия: другие даты и книги."""
    test_cases = [
        (
            6, 1800, datetime(2026, 10, 15), 1350,
            "Происхождение видов — в сентябре заказов нет",
        ),
        (
            7, 500, datetime(2026, 10, 15), 375,
            "Айболит — заказов нет вообще, скидка есть",
        ),
        (
            1, 1500, datetime(2026, 11, 15), 1125,
            "Война и мир на 15.11 — в октябре заказов не было",
        ),
        (
            2, 1200, datetime(2026, 10, 1), 1200,
            "1 октября: предыдущий месяц всё ещё сентябрь, заказ есть",
        ),
        (
            3, 1000, datetime(2026, 1, 15), 750,
            "15 января: предыдущий месяц — декабрь прошлого года",
        ),
    ]
    return _run_cases("ДОПОЛНИТЕЛЬНЫЕ ТЕСТЫ", test_cases)


def _check_month_ranges():
    """Границы месяца: 1-е число, последний день и переход через год."""
    checks = [
        (datetime(2026, 10, 1), ("2026-09-01", "2026-09-30"), "1 октября → сентябрь"),
        (datetime(2026, 10, 31), ("2026-09-01", "2026-09-30"), "31 октября → сентябрь"),
        (datetime(2026, 1, 1), ("2025-12-01", "2025-12-31"), "1 января → декабрь прошлого года"),
    ]
    passed = 0
    for date, expected, comment in checks:
        result = get_previous_month_range(date)
        status = "✅" if result == expected else "❌"
        if result == expected:
            passed += 1
        print(
            f"{status} Диапазон {date.date()}: {result[0]} — {result[1]} "
            f"(ожидалось {expected[0]} — {expected[1]}) — {comment}"
        )
    return passed, len(checks)


def _check_negative_quantity():
    """Отрицательный остаток не меняет цену: формула смотрит только заказы."""
    from models import Product

    book = Product(
        product_id=4,
        genre="Поэзия",
        author="Пушкин А.С.",
        name="Евгений Онегин",
        price=800,
        quantity=-1,
    )
    date = datetime(2026, 10, 15)
    result = book.price_with_discount_auto(date)
    expected = 600
    status = "✅" if result == expected else "❌"
    print(
        f"{status} Товар 4 на {date.date()}: количество -1, 800 → {result} "
        f"(ожидалось {expected}) — остаток в расчёте скидки не участвует"
    )
    return 1 if result == expected else 0, 1


def run_boundary_tests():
    """Пять граничных случаев из домашнего задания пары 6."""
    print("=" * 70)
    print("ГРАНИЧНЫЕ СЛУЧАИ")
    print("=" * 70)
    range_passed, range_total = _check_month_ranges()

    test_cases = [
        (5, 2000, datetime(2026, 10, 1), 1500, "1-е число месяца, заказов нет → скидка"),
        (1, 1500, datetime(2026, 10, 31), 1500, "Последний день месяца: прошлый всё ещё сентябрь"),
        (4, 0, datetime(2026, 10, 15), 0, "Нулевая цена, заказов нет → 0"),
        (3, 1000, datetime(2026, 11, 20), 750, "Заказ был в сентябре, в октябре — нет"),
    ]
    passed = range_passed
    total = range_total
    for product_id, price, date, expected, comment in test_cases:
        result = calculate_price_with_discount(product_id, price, date)
        status = "✅" if result == expected else "❌"
        if result == expected:
            passed += 1
        total += 1
        print(
            f"{status} Товар {product_id} на {date.date()}: {price} → {result} "
            f"(ожидалось {expected}) — {comment}"
        )

    qty_passed, qty_total = _check_negative_quantity()
    passed += qty_passed
    total += qty_total
    print("=" * 70)
    print(f"Пройдено: {passed} / {total}")
    return passed, total


def demo_product_method():
    """Проверка метода Product.price_with_discount_auto."""
    from models import Product

    date = datetime(2026, 10, 15)
    book = Product(
        product_id=4,
        genre="Поэзия",
        author="Пушкин А.С.",
        name="Евгений Онегин",
        price=800,
        quantity=10,
    )
    print()
    print(f"Базовая цена: {book.price}")
    print(f"Со скидкой: {book.price_with_discount_auto(date)}")


if __name__ == "__main__":
    groups = [run_tests(), run_extra_tests(), run_boundary_tests()]
    demo_product_method()
    print()
    passed = sum(item[0] for item in groups)
    total = sum(item[1] for item in groups)
    print_test_report(passed, total)
    if passed != total:
        raise SystemExit(1)
