"""Проверка вывода полей каталога (вариант 13 — книги)."""

import tkinter as tk

import database as db
from catalog import create_product_card
from styles import COLOR_HIGHLIGHT, COLOR_MAIN_BG

# 0 id, 1 жанр, 2 автор, 3 название, 4 цена, 5 количество, 6 обложка.
# В шаблоне обуви полей 8 и другие индексы. У книг размера нет.
IDX_NAME = 3
IDX_PRICE = 4
IDX_QTY = 5
IDX_COVER = 6
REQUIRED_FIELDS = 7


def test_fields():
    """Проверяет, что у каждой книги хватает полей для макета."""
    products = db.get_all_products()
    print(f"Всего товаров: {len(products)}")
    errors = 0
    for product in products:
        if len(product) < REQUIRED_FIELDS:
            print(f"❌ Товар id={product[0]}: мало полей ({len(product)})")
            errors += 1
    if errors == 0:
        print("✅ Все товары содержат нужные поля")
    else:
        print(f"❌ Найдено ошибок: {errors}")
    return errors == 0


def test_prices():
    """У всех товаров цена задана и не None."""
    for product in db.get_all_products():
        if product[IDX_PRICE] is None:
            print(f"❌ Товар id={product[0]}: нет цены")
            return False
    print("✅ У всех товаров есть цена")
    return True


def test_quantity():
    """Количество не бывает отрицательным."""
    for product in db.get_all_products():
        qty = product[IDX_QTY]
        if qty is None or qty < 0:
            print(f"❌ Товар id={product[0]}: неверное количество ({qty})")
            return False
    print("✅ У всех товаров количество ≥ 0")
    return True


def test_has_image():
    """Хотя бы у одной книги в базе указана обложка."""
    covers = [product[IDX_COVER] for product in db.get_all_products()]
    if any(covers):
        return True
    print("❌ Ни у одного товара нет изображения")
    return False


def _card_state(root, product):
    """Собирает фон и подписи одной карточки."""
    holder = tk.Frame(root)
    create_product_card(holder, product)
    card = next(
        widget for widget in holder.winfo_children()
        if isinstance(widget, tk.Frame) and str(widget.cget("relief")) == "solid"
    )
    texts = []
    for frame in card.winfo_children():
        for widget in frame.winfo_children():
            if isinstance(widget, tk.Label) and widget.cget("text"):
                texts.append(widget.cget("text"))
    state = (str(card.cget("bg")).lower(), texts)
    holder.destroy()
    return state


def test_edge_cases():
    """Пустые поля, ноль, границы 5 и 6, длинное имя, кириллица, большая цена."""
    root = tk.Tk()
    root.withdraw()
    errors = 0

    def check(title, condition):
        nonlocal errors
        if condition:
            print(f"✅ {title}")
        else:
            print(f"❌ {title}")
            errors += 1

    bg, texts = _card_state(root, (99, "Роман", "Автор", "", 100, 5, ""))
    joined = " | ".join(texts)
    check("пустое название → [Без названия]", "[Без названия]" in joined)
    check("количество 5 — «мало» и белый фон", "мало (5)" in joined and bg == COLOR_MAIN_BG.lower())

    bg, texts = _card_state(root, (99, "Роман", "Автор", "Книга", 0, 0, ""))
    joined = " | ".join(texts)
    check("нулевая цена → 0 руб.", "0 руб." in joined)
    check("количество 0 — подсветка", bg == COLOR_HIGHLIGHT.lower())

    bg, texts = _card_state(root, (99, "", "", "Книга", 100, 6, "war.png"))
    joined = " | ".join(texts)
    check("количество 6 — «много» и белый фон", "много (6)" in joined and bg == COLOR_MAIN_BG.lower())
    check("пустой автор и жанр подписаны", "[Без производства]" in joined and "[Без категории]" in joined)

    long_name = "Очень длинное название книги " * 6
    _, texts = _card_state(root, (99, "Роман", "Автор", long_name, 100, 10, ""))
    check("длинное название выводится целиком", any(long_name in text for text in texts))

    _, texts = _card_state(root, (1, "Роман", "Толстой Л.Н.", "Война и мир", 1500, 5, "war.png"))
    check("кириллическое название не портится", any("Война и мир" in text for text in texts))

    _, texts = _card_state(root, (99, "Роман", "Автор", "Редкая книга", 2_000_000, 1, ""))
    joined = " | ".join(texts)
    check("цена больше миллиона читается с пробелами", "1 500 000.00 руб." in joined)

    root.destroy()
    return errors == 0


def test_db_available():
    """Проверяет, что база открывается и возвращает список."""
    try:
        products = db.get_all_products()
        return isinstance(products, list)
    except Exception as error:
        print(f"❌ БД недоступна: {error}")
        return False


def test_products_count():
    """В каталоге есть хотя бы одна книга."""
    return len(db.get_all_products()) > 0


def test_product_fields():
    """У каждой книги семь полей, от id до обложки."""
    for product in db.get_all_products():
        if len(product) < REQUIRED_FIELDS:
            print(f"❌ Товар id={product[0]}: мало полей ({len(product)})")
            return False
    return True


def test_prices_are_numbers():
    """Цена — число. В строке книги это индекс 4."""
    for product in db.get_all_products():
        if not isinstance(product[IDX_PRICE], (int, float)):
            print(f"❌ Товар id={product[0]}: цена не число")
            return False
    return True


def test_quantity_not_negative():
    """Количество не бывает отрицательным. Индекс 5, не обложка."""
    for product in db.get_all_products():
        qty = product[IDX_QTY]
        if qty is None or qty < 0:
            print(f"❌ Товар id={product[0]}: отрицательное количество")
            return False
    return True


def test_names_not_empty():
    """У каждой книги есть название. В строке это индекс 3."""
    for product in db.get_all_products():
        name = product[IDX_NAME]
        if name is None or not str(name).strip():
            print(f"❌ Товар id={product[0]}: пустое название")
            return False
    return True


def run_all_tests():
    """Прогон проверок базы. Возвращает успех всего набора."""
    tests = [
        ("БД доступна", test_db_available),
        ("Товары загружены", test_products_count),
        ("У всех товаров нужные поля", test_product_fields),
        ("Все цены — числа", test_prices_are_numbers),
        ("Количество не отрицательное", test_quantity_not_negative),
        ("Названия не пустые", test_names_not_empty),
        ("Хотя бы у одного товара есть изображение", test_has_image),
    ]
    print("=" * 60)
    print("ТЕСТИРОВАНИЕ КАТАЛОГА")
    print("=" * 60)
    passed = 0
    for name, func in tests:
        result = func()
        status = "✅" if result else "❌"
        if result:
            passed += 1
        print(f"{status} {name}")
    print("=" * 60)
    print(f"Пройдено: {passed} / {len(tests)}")
    return passed == len(tests)


def main():
    ok = all([
        run_all_tests(),
        test_fields(),
        test_prices(),
        test_quantity(),
        test_edge_cases(),
    ])
    if not ok:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
