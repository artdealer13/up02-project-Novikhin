"""Карточка товара по макету каталога (вариант 13 — книги)."""

import tkinter as tk
from datetime import datetime

from discount import calculate_price_with_discount
from resources import get_product_image
from styles import (
    COLOR_ACCENT,
    COLOR_HIGHLIGHT,
    COLOR_MAIN_BG,
    font,
    FONT_SIZE_HEADER,
    FONT_SIZE_NORMAL,
)

# Индексы строки «Товар»:
# 0 id, 1 жанр, 2 автор, 3 название, 4 цена, 5 количество, 6 обложка
IDX_ID = 0
IDX_GENRE = 1
IDX_AUTHOR = 2
IDX_NAME = 3
IDX_PRICE = 4
IDX_QTY = 5
IDX_COVER = 6


def _field(product, index, default=None):
    """Поле строки товара. Короткой или пустой строки не хватает — заглушка."""
    try:
        value = product[index]
    except (TypeError, IndexError):
        return default
    return default if value is None else value


def _as_number(value, default=0):
    """Число из ячейки. Пустое и текст не роняют карточку."""
    if value is None or value == "" or isinstance(value, bool):
        return default
    if isinstance(value, (int, float)):
        return value
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def _as_qty(value):
    """Количество. Целое остаётся целым, мусор считается нулём."""
    number = _as_number(value, 0)
    if isinstance(number, float) and number.is_integer():
        return int(number)
    return number


def _text(value, placeholder):
    """Пустая ячейка заменяется подписью. Непустой текст не обрезается."""
    if value is None:
        return placeholder
    text = str(value)
    if not text.strip():
        return placeholder
    return text


def create_product_card(parent, product, refresh=None):
    """Создаёт карточку книги по макету."""
    qty = _as_qty(_field(product, IDX_QTY, 0))
    bg_color = _get_card_color(qty)

    card = tk.Frame(parent, bg=bg_color, bd=1, relief="solid")
    card.pack(fill="x", padx=10, pady=(5, 0))

    _add_image(card, product, bg_color)
    _add_text_info(card, product, bg_color, qty)
    _bind_card_click(card, parent, product, refresh)

    # Линия между карточками — акцентный цвет КИМ
    tk.Frame(parent, bg=COLOR_ACCENT, height=1).pack(fill="x", padx=10, pady=(5, 0))
    return card


def _get_card_color(qty):
    """
    Возвращает цвет фона карточки.

    Порог КИМ — 3. У книг нет таблицы размеров,
    поэтому сравниваем уже итоговое количество.

    :param qty: количество товара
    :return: HEX-цвет
    """
    # 3 тоже подсвечивается: в КИМ «меньше или равно трём».
    return COLOR_HIGHLIGHT if qty <= 3 else COLOR_MAIN_BG


def _add_image(card, product, bg_color):
    """Добавляет обложку или заглушку picture.png."""
    img_frame = tk.Frame(card, bg=bg_color)
    img_frame.pack(side="left", padx=10, pady=10)

    # Битый файл или пустой путь не должны закрывать каталог.
    try:
        photo = get_product_image(_field(product, IDX_COVER, ""), size=(100, 100))
    except Exception:
        photo = None
    if photo:
        img_label = tk.Label(img_frame, image=photo, bg=bg_color)
        img_label.image = photo
        img_label.pack()
    else:
        tk.Label(
            img_frame, text="[НЕТ ФОТО]", bg=bg_color, width=10, height=5
        ).pack()


def _add_text_info(card, product, bg_color, qty):
    """Добавляет текстовые поля карточки."""
    text_frame = tk.Frame(card, bg=bg_color)
    text_frame.pack(side="left", fill="both", expand=True, padx=10, pady=10)

    name = _text(_field(product, IDX_NAME, ""), "[Без названия]")
    author = _text(_field(product, IDX_AUTHOR, ""), "[Без производства]")
    category = _text(_field(product, IDX_GENRE, ""), "[Без категории]")
    # В таблице книг нет столбца «состав»
    composition = "[Не указан]"
    raw_price = _as_number(_field(product, IDX_PRICE, 0), 0)
    try:
        sale_price = calculate_price_with_discount(
            _field(product, IDX_ID, None), raw_price, datetime.now()
        )
    except Exception:
        # Сбой чтения заказов не должен ронять карточку.
        sale_price = raw_price

    # Длинное название переносится, кириллица выводится как есть
    _add_label(
        text_frame, f"{author} | {name}", bg_color,
        bold=True, size=FONT_SIZE_HEADER, wraplength=560,
    )
    _add_label(text_frame, f"Категория: {category}", bg_color)
    _add_label(text_frame, f"Количество: {_indicator(qty)} ({qty})", bg_color)
    _add_label(text_frame, f"Состав: {composition}", bg_color)
    _add_label(
        text_frame, _format_price(sale_price), bg_color,
        bold=True, size=FONT_SIZE_HEADER, align="e",
    )


def _add_label(parent, text, bg_color, bold=False,
               size=FONT_SIZE_NORMAL, align="w", wraplength=0):
    """Добавляет одну метку. Шрифт задаётся здесь, а не в каждой строке."""
    tk.Label(
        parent, text=text, font=font(size, bold=bold),
        bg=bg_color, anchor=align, justify="left", wraplength=wraplength,
    ).pack(fill="x")


def _indicator(qty):
    """
    Индикатор «много/мало» (порог 5).

    :param qty: количество товара
    :return: «много» или «мало»
    """
    # Строго больше пяти. Пустое значение и текст приводим к числу.
    qty = _as_qty(qty)
    return "много" if qty > 5 else "мало"


def count_indicators(products, qty_index=IDX_QTY):
    """Считает, у скольких товаров «много» и «мало»."""
    many = 0
    few = 0
    for product in products:
        qty = _as_qty(_field(product, qty_index, 0))
        if _indicator(qty) == "много":
            many += 1
        else:
            few += 1
    return many, few


def _format_price(price):
    """Цена для карточки. Ноль — «0 руб.», миллион и больше — с пробелами."""
    if price == 0:
        return "0 руб."
    if abs(price) >= 1_000_000:
        return f"{price:,.2f}".replace(",", " ") + " руб."
    return f"{price:.2f} руб."


def _bind_card_click(widget, parent, product, refresh=None):
    """Клик по карточке и подписям открывает форму просмотра."""
    widget.bind(
        "<Button-1>",
        lambda _event: _open_view(parent, product, refresh),
    )
    for child in widget.winfo_children():
        _bind_card_click(child, parent, product, refresh)


def _open_view(parent, product, refresh=None):
    """Открывает форму просмотра выбранной книги."""
    from view_form import ViewForm

    ViewForm(parent.winfo_toplevel(), product, on_add_to_order=refresh)
