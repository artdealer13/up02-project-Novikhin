"""Отладка каталога: границы порогов и плохие данные не роняют карточку."""

import tkinter as tk

import database as db
import main_catalog
from catalog import (
    IDX_NAME,
    IDX_PRICE,
    IDX_QTY,
    _format_price,
    _get_card_color,
    _indicator,
    create_product_card,
)
from discount import calculate_price_with_discount
from datetime import datetime
from main_catalog import CatalogWindow
from styles import COLOR_HIGHLIGHT, COLOR_MAIN_BG


def _solid_cards(parent):
    """Карточки товара, без разделительной линии."""
    return [
        widget for widget in parent.winfo_children()
        if isinstance(widget, tk.Frame) and str(widget.cget("relief")) == "solid"
    ]


def _describe(card):
    """Фон, подписи и признак картинки или заглушки."""
    texts = []
    has_image = False
    for frame in card.winfo_children():
        for widget in frame.winfo_children():
            if not isinstance(widget, tk.Label):
                continue
            text = widget.cget("text")
            if text:
                texts.append(text)
            image = str(widget.cget("image"))
            if image or (text and "НЕТ ФОТО" in text):
                has_image = True
    return str(card.cget("bg")).lower(), texts, has_image


def _expect(errors, title, condition):
    """Печатает одну проверку и считает провал."""
    if condition:
        print(f"✅ {title}")
        return errors
    print(f"❌ {title}")
    return errors + 1


def test_database():
    """Семь книг из базы: подсветка, индикатор, цена, картинка."""
    print("=" * 70)
    print("КАТАЛОГ ИЗ БАЗЫ")
    print("=" * 70)
    win = CatalogWindow(require_login=False)
    win.root.update()
    cards = _solid_cards(win.catalog_frame)
    products = db.get_all_products()
    errors = 0
    errors = _expect(errors, f"карточек {len(products)}", len(cards) == len(products) == 7)
    highlighted = 0
    for product, card in zip(products, cards):
        qty = product[IDX_QTY]
        bg, texts, has_image = _describe(card)
        joined = " | ".join(texts)
        expected_bg = _get_card_color(qty).lower()
        sale = calculate_price_with_discount(
            product[0], product[IDX_PRICE], datetime.now()
        )
        mark = "подсветка" if expected_bg == COLOR_HIGHLIGHT.lower() else "белый"
        if expected_bg == COLOR_HIGHLIGHT.lower():
            highlighted += 1
        ok = (
            bg == expected_bg
            and product[IDX_NAME] in joined
            and f"{_indicator(qty)} ({qty})" in joined
            and "[Не указан]" in joined
            and _format_price(sale) in joined
            and has_image
        )
        errors = _expect(
            errors,
            f"{product[IDX_NAME]}: qty={qty}, {mark}, {_indicator(qty)}",
            ok,
        )
    errors = _expect(errors, "подсвечено 2 книги", highlighted == 2)
    return errors, win


def test_boundaries(win):
    """Чек-лист пары и три дополнительных случая."""
    print("=" * 70)
    print("ГРАНИЧНЫЕ СЛУЧАИ")
    print("=" * 70)
    holder = tk.Frame(win.root)
    errors = 0

    def show(product):
        before = len(_solid_cards(holder))
        create_product_card(holder, product)
        cards = _solid_cards(holder)
        if len(cards) != before + 1:
            return None
        return _describe(cards[-1])

    cases = [
        ("количество 0 — подсветка и «мало»",
         (1, "Роман", "Автор", "Книга", 100, 0, ""),
         lambda s: s[0] == COLOR_HIGHLIGHT.lower() and "мало (0)" in " | ".join(s[1])),
        ("количество 3 — подсветка и «мало»",
         (1, "Роман", "Автор", "Книга", 100, 3, ""),
         lambda s: s[0] == COLOR_HIGHLIGHT.lower() and "мало (3)" in " | ".join(s[1])),
        ("количество 4 — белый фон и «мало»",
         (1, "Роман", "Автор", "Книга", 100, 4, ""),
         lambda s: s[0] == COLOR_MAIN_BG.lower() and "мало (4)" in " | ".join(s[1])),
        ("количество 5 — белый фон и «мало»",
         (1, "Роман", "Автор", "Книга", 100, 5, ""),
         lambda s: s[0] == COLOR_MAIN_BG.lower() and "мало (5)" in " | ".join(s[1])),
        ("количество 6 — белый фон и «много»",
         (1, "Роман", "Автор", "Книга", 100, 6, ""),
         lambda s: s[0] == COLOR_MAIN_BG.lower() and "много (6)" in " | ".join(s[1])),
        ("количество 100 — белый фон и «много»",
         (1, "Роман", "Автор", "Книга", 100, 100, ""),
         lambda s: s[0] == COLOR_MAIN_BG.lower() and "много (100)" in " | ".join(s[1])),
        ("нет файла обложки — заглушка",
         (1, "Роман", "Автор", "Книга", 100, 10, "no-such.png"),
         lambda s: s[2]),
        ("пустая обложка — заглушка",
         (1, "Роман", "Автор", "Книга", 100, 10, ""),
         lambda s: s[2]),
        ("пустое название",
         (1, "Роман", "Автор", "", 100, 10, ""),
         lambda s: "[Без названия]" in " | ".join(s[1])),
        ("название из пробелов",
         (1, "Роман", "Автор", "   ", 100, 10, ""),
         lambda s: "[Без названия]" in " | ".join(s[1])),
        ("пустой состав",
         (1, "Роман", "Автор", "Книга", 100, 10, ""),
         lambda s: "[Не указан]" in " | ".join(s[1])),
        ("цена 0",
         (1, "Роман", "Автор", "Книга", 0, 10, ""),
         lambda s: "0 руб." in " | ".join(s[1])),
        ("цена пустая",
         (1, "Роман", "Автор", "Книга", "", 10, ""),
         lambda s: "0 руб." in " | ".join(s[1])),
        ("цена NULL",
         (1, "Роман", "Автор", "Книга", None, 10, ""),
         lambda s: "0 руб." in " | ".join(s[1])),
        ("кириллица",
         (1, "Роман", "Толстой", "Война и мир", 100, 10, ""),
         lambda s: "Война и мир" in " | ".join(s[1])),
    ]
    for title, product, rule in cases:
        try:
            state = show(product)
            errors = _expect(errors, title, state is not None and rule(state))
        except Exception as error:
            print(f"❌ {title}: {type(error).__name__}: {error}")
            errors += 1

    long_name = "Очень длинное название книги " * 5
    mixed = "Война и мир / War and Peace"
    extra = [
        ("название длиннее 100 символов",
         (1, "Роман", "Автор", long_name, 100, 10, ""),
         lambda s: len(long_name) > 100 and any(long_name in text for text in s[1])),
        ("цена больше миллиона",
         (99, "Роман", "Автор", "Редкая книга", 2_000_000, 1, ""),
         lambda s: "1 500 000.00 руб." in " | ".join(s[1])),
        ("кириллица и латиница в одной строке",
         (1, "Роман", "Автор", mixed, 100, 10, ""),
         lambda s: mixed in " | ".join(s[1])),
    ]
    print("-" * 70)
    for title, product, rule in extra:
        try:
            state = show(product)
            errors = _expect(errors, title, state is not None and rule(state))
        except Exception as error:
            print(f"❌ {title}: {type(error).__name__}: {error}")
            errors += 1
    return errors


def test_bad_rows(win):
    """Строки, на которых карточка раньше падала."""
    print("=" * 70)
    print("ПЛОХИЕ СТРОКИ")
    print("=" * 70)
    holder = tk.Frame(win.root)
    errors = 0
    rows = [
        ("короткая строка без обложки", (1, "Роман", "Автор", "Книга", 100, 0)),
        ("количество строкой 3", (1, "Роман", "Автор", "Книга", 100, "3", "")),
        ("количество текстом", (1, "Роман", "Автор", "Книга", 100, "нет", "")),
        ("цена текстом", (1, "Роман", "Автор", "Книга", "нет", 4, "")),
        ("пустой кортеж", ()),
        ("вместо товара None", None),
    ]
    for title, product in rows:
        try:
            create_product_card(holder, product)
            errors = _expect(errors, title, True)
        except Exception as error:
            print(f"❌ {title}: {type(error).__name__}: {error}")
            errors += 1

    # Строка «3» должна попасть в подсветку, мусор — в ноль.
    cards = _solid_cards(holder)
    if len(cards) >= 2:
        bg, texts, _has = _describe(cards[1])
        errors = _expect(
            errors,
            "строка «3» подсвечивается",
            bg == COLOR_HIGHLIGHT.lower() and "мало (3)" in " | ".join(texts),
        )
    else:
        errors = _expect(errors, "строка «3» подсвечивается", False)
    if len(cards) >= 4:
        _bg, texts, _has = _describe(cards[3])
        errors = _expect(errors, "текст в цене → 0 руб.", "0 руб." in " | ".join(texts))
    else:
        errors = _expect(errors, "текст в цене → 0 руб.", False)

    original = main_catalog.create_product_card

    def broken(parent, product):
        raise RuntimeError("битая строка")

    main_catalog.create_product_card = broken
    try:
        win.load_products()
        labels = [
            widget.cget("text")
            for widget in win.catalog_frame.winfo_children()
            if isinstance(widget, tk.Label)
        ]
        errors = _expect(
            errors,
            "сбой карточки не закрывает окно",
            win.root.winfo_exists() and any("Не удалось показать товар" in text for text in labels),
        )
    except Exception as error:
        print(f"❌ сбой карточки не закрывает окно: {type(error).__name__}: {error}")
        errors += 1
    finally:
        main_catalog.create_product_card = original
    return errors


def main():
    errors, win = test_database()
    try:
        errors += test_boundaries(win)
        errors += test_bad_rows(win)
    finally:
        win.root.destroy()
    print("=" * 70)
    if errors:
        print(f"Ошибок: {errors}")
        raise SystemExit(1)
    print("Отладка: все проверки пройдены")


if __name__ == "__main__":
    main()
