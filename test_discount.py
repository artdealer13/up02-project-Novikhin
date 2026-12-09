"""Тестирование алгоритма скидки (вариант 13 — книги)."""

from datetime import datetime

from discount import calculate_price_with_discount, get_previous_month_range


def _run_cases(title, test_cases):
    """Печатает набор тестов и возвращает число успешных."""
    print("=" * 60)
    print(title)
    print("=" * 60)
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
    print("=" * 60)
    print(f"Пройдено: {passed} / {len(test_cases)}")
    return passed == len(test_cases)


def run_tests():
    """Пять основных проверок на дате 15.10.2026 (прошлый месяц — сентябрь)."""
    date = datetime(2026, 10, 15)
    start, end = get_previous_month_range(date)
    print(f"Дата расчёта: {date.date()}, предыдущий месяц: {start} — {end}")

    # Цены взяты из таблицы «Товар». Заказы сентября есть только у id 1, 2 и 3.
    test_cases = [
        (1, 1500, date, 1500, "Война и мир — заказ 15.09, скидки нет"),
        (2, 1200, date, 1200, "Мастер и Маргарита — заказ 20.09, скидки нет"),
        (3, 1000, date, 1000, "Преступление и наказание — заказ 25.09, скидки нет"),
        (4, 800, date, 600, "Евгений Онегин — заказов нет → 25%"),
        (5, 2000, date, 1500, "Властелин колец — заказов нет → 25%"),
    ]
    return _run_cases("ТЕСТИРОВАНИЕ АЛГОРИТМА СКИДКИ", test_cases)


def run_extra_tests():
    """Домашнее задание: ещё 5 тестов на другие даты и книги."""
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
    return _run_cases("ДОПОЛНИТЕЛЬНЫЕ ТЕСТЫ (ДЗ)", test_cases)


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
    base_ok = run_tests()
    print()
    extra_ok = run_extra_tests()
    demo_product_method()
    if not (base_ok and extra_ok):
        raise SystemExit(1)
