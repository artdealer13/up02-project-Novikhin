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
    """
    Создаёт карточку книги по макету.

    Слева обложка, справа автор и название, жанр, остаток и цена со скидкой.
    При количестве ≤ 3 фон светло-красный.
    """
    qty = product[IDX_QTY]
    bg_color = COLOR_HIGHLIGHT if qty <= 3 else COLOR_MAIN_BG

    card = tk.Frame(parent, bg=bg_color, bd=1, relief="solid")
    card.pack(fill="x", padx=10, pady=(5, 0))

    img_frame = tk.Frame(card, bg=bg_color)
    img_frame.pack(side="left", padx=10, pady=10)

    photo = get_product_image(product[IDX_COVER], size=(100, 100))
    if photo:
        img_label = tk.Label(img_frame, image=photo, bg=bg_color)
        img_label.image = photo  # без ссылки картинку удалит сборщик мусора
        img_label.pack()
    else:
        tk.Label(img_frame, text="[НЕТ ФОТО]", bg=bg_color, width=10, height=5).pack()

    text_frame = tk.Frame(card, bg=bg_color)
    text_frame.pack(side="left", fill="both", expand=True, padx=10, pady=10)

    # В варианте 13 «производство» макета — это автор книги
    title = f"{product[IDX_AUTHOR]} | {product[IDX_NAME]}"
    tk.Label(
        text_frame, text=title, font=font(FONT_SIZE_HEADER, bold=True),
        bg=bg_color, anchor="w",
    ).pack(fill="x")

    tk.Label(
        text_frame, text=f"Категория: {product[IDX_GENRE]}",
        font=font(FONT_SIZE_NORMAL), bg=bg_color, anchor="w",
    ).pack(fill="x")

    indicator = "много" if qty > 5 else "мало"
    tk.Label(
        text_frame, text=f"Количество: {indicator} ({qty})",
        font=font(FONT_SIZE_NORMAL), bg=bg_color, anchor="w",
    ).pack(fill="x")

    # Отдельного поля «состав» в таблице книг нет
    tk.Label(
        text_frame, text="Состав: не указан",
        font=font(FONT_SIZE_NORMAL), bg=bg_color, anchor="w",
    ).pack(fill="x")

    sale_price = calculate_price_with_discount(
        product[IDX_ID], product[IDX_PRICE], datetime.now()
    )
    tk.Label(
        text_frame, text=f"{sale_price:.2f} руб.",
        font=font(FONT_SIZE_HEADER, bold=True), bg=bg_color, anchor="e",
    ).pack(fill="x")

    # Линия между карточками — акцентный цвет КИМ
    tk.Frame(parent, bg=COLOR_ACCENT, height=1).pack(fill="x", padx=10, pady=(5, 0))
    return card
