"""Карточка товара по макету каталога (вариант 13 — книги)."""

import os
import tkinter as tk
from datetime import datetime
from pathlib import Path

from PIL import Image, ImageTk

from config import COLOR_HIGHLIGHT, FONT_FAMILY
from discount import calculate_price_with_discount

# Индексы строки «Товар»:
# 0 id, 1 жанр, 2 автор, 3 название, 4 цена, 5 количество, 6 обложка
IDX_ID = 0
IDX_GENRE = 1
IDX_AUTHOR = 2
IDX_NAME = 3
IDX_PRICE = 4
IDX_QTY = 5
IDX_COVER = 6

RESOURCES = Path(__file__).resolve().parent / "resources"
PLACEHOLDER = RESOURCES / "picture.png"


def _cover_path(cover):
    """Путь к обложке или к заглушке, если файла нет."""
    if cover:
        candidate = RESOURCES / Path(str(cover)).name
        if candidate.is_file():
            return candidate
    return PLACEHOLDER


def create_product_card(parent, product):
    """
    Создаёт карточку книги по макету.

    Слева обложка, справа автор и название, жанр, остаток и цена со скидкой.
    При количестве ≤ 3 фон светло-красный.
    """
    qty = product[IDX_QTY]
    bg_color = COLOR_HIGHLIGHT if qty <= 3 else "white"

    card = tk.Frame(parent, bg=bg_color, bd=1, relief="solid")
    card.pack(fill="x", padx=10, pady=(5, 0))

    img_frame = tk.Frame(card, bg=bg_color)
    img_frame.pack(side="left", padx=10, pady=10)

    image_path = _cover_path(product[IDX_COVER])
    if not os.path.exists(image_path):
        image_path = PLACEHOLDER

    try:
        img = Image.open(image_path).resize((100, 100))
        photo = ImageTk.PhotoImage(img)
        img_label = tk.Label(img_frame, image=photo, bg=bg_color)
        img_label.image = photo  # без ссылки картинку удалит сборщик мусора
        img_label.pack()
    except Exception:
        tk.Label(img_frame, text="[ФОТО]", bg=bg_color, width=10, height=5).pack()

    text_frame = tk.Frame(card, bg=bg_color)
    text_frame.pack(side="left", fill="both", expand=True, padx=10, pady=10)

    # В варианте 13 «производство» макета — это автор книги
    title = f"{product[IDX_AUTHOR]} | {product[IDX_NAME]}"
    tk.Label(
        text_frame, text=title, font=(FONT_FAMILY, 14, "bold"),
        bg=bg_color, anchor="w",
    ).pack(fill="x")

    tk.Label(
        text_frame, text=f"Категория: {product[IDX_GENRE]}",
        font=(FONT_FAMILY, 11), bg=bg_color, anchor="w",
    ).pack(fill="x")

    indicator = "много" if qty > 5 else "мало"
    tk.Label(
        text_frame, text=f"Количество: {indicator} ({qty})",
        font=(FONT_FAMILY, 11), bg=bg_color, anchor="w",
    ).pack(fill="x")

    # Отдельного поля «состав» в таблице книг нет
    tk.Label(
        text_frame, text="Состав: не указан",
        font=(FONT_FAMILY, 11), bg=bg_color, anchor="w",
    ).pack(fill="x")

    sale_price = calculate_price_with_discount(
        product[IDX_ID], product[IDX_PRICE], datetime.now()
    )
    tk.Label(
        text_frame, text=f"{sale_price:.2f} руб.",
        font=(FONT_FAMILY, 14, "bold"), bg=bg_color, anchor="e",
    ).pack(fill="x")

    # Линия между карточками
    tk.Frame(parent, bg="#70B2AF", height=1).pack(fill="x", padx=10, pady=(5, 0))
    return card
