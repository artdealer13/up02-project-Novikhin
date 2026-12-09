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


def create_product_card(parent, product):
    """Создаёт карточку книги по макету."""
    qty = product[IDX_QTY]
    if qty is None:
        qty = 0
    bg_color = _get_card_color(qty)

    card = tk.Frame(parent, bg=bg_color, bd=1, relief="solid")
    card.pack(fill="x", padx=10, pady=(5, 0))

    _add_image(card, product, bg_color)
    _add_text_info(card, product, bg_color, qty)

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

    photo = get_product_image(product[IDX_COVER], size=(100, 100))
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

    name = product[IDX_NAME] if product[IDX_NAME] else "[Без названия]"
    author = product[IDX_AUTHOR] if product[IDX_AUTHOR] else "[Без производства]"
    category = product[IDX_GENRE] if product[IDX_GENRE] else "[Без категории]"
    # В таблице книг нет столбца «состав»
    composition = "[Не указан]"
    raw_price = product[IDX_PRICE]
    if raw_price is None or raw_price == "":
        raw_price = 0
    sale_price = calculate_price_with_discount(
        product[IDX_ID], raw_price, datetime.now()
    )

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
    # Строго больше пяти. На 5 и на отрицательном остатке — «мало».
    return "много" if qty > 5 else "мало"


def count_indicators(products, qty_index=IDX_QTY):
    """Считает, у скольких товаров «много» и «мало»."""
    many = 0
    few = 0
    for product in products:
        qty = product[qty_index]
        if qty is None:
            qty = 0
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
