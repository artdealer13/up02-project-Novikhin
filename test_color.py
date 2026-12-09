"""Тестирование подсветки #ff8080 при количестве ≤ 3."""

from catalog import _get_card_color
from styles import COLOR_HIGHLIGHT, COLOR_MAIN_BG


def _run_cases(title, test_cases):
    """Печатает набор проверок и возвращает успех."""
    print("=" * 60)
    print(title)
    print("=" * 60)
    passed = 0
    for qty, expected, comment in test_cases:
        result = _get_card_color(qty)
        status = "✅" if result == expected else "❌"
        if result == expected:
            passed += 1
        print(f"{status} qty={qty}: {result} (ожидалось {expected}) — {comment}")
    print("=" * 60)
    print(f"Пройдено: {passed} / {len(test_cases)}")
    return passed == len(test_cases)


def test_color():
    """Граница порога: 3 подсвечивается, 4 — уже нет."""
    test_cases = [
        (10, COLOR_MAIN_BG, "10 > 3"),
        (5, COLOR_MAIN_BG, "5 > 3"),
        (4, COLOR_MAIN_BG, "4 > 3"),
        (3, COLOR_HIGHLIGHT, "3 ≤ 3 (граница!)"),
        (2, COLOR_HIGHLIGHT, "2 ≤ 3"),
        (0, COLOR_HIGHLIGHT, "0 ≤ 3"),
    ]
    return _run_cases("ТЕСТИРОВАНИЕ ПОДСВЕТКИ", test_cases)


def test_color_extra():
    """Большое число и отрицательный остаток."""
    test_cases = [
        (100, COLOR_MAIN_BG, "большое число"),
        (-1, COLOR_HIGHLIGHT, "отрицательное"),
    ]
    return _run_cases("ДОПОЛНИТЕЛЬНЫЕ ТЕСТЫ ПОДСВЕТКИ", test_cases)


if __name__ == "__main__":
    ok = test_color() and test_color_extra()
    if not ok:
        raise SystemExit(1)
