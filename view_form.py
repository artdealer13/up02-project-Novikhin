"""Форма просмотра выбранной книги."""

import tkinter as tk
from datetime import datetime
from tkinter import messagebox

from catalog import (
    IDX_AUTHOR,
    IDX_COVER,
    IDX_GENRE,
    IDX_ID,
    IDX_NAME,
    IDX_PRICE,
    _as_number,
    _field,
    _format_price,
    _text,
)
from discount import calculate_price_with_discount
from error_handler import validate_positive_int
from resources import get_product_image
from styles import (
    COLOR_MAIN_BG,
    COLOR_SECONDARY_BG,
    FONT_SIZE_NORMAL,
    FONT_SIZE_TITLE,
    font,
    make_button,
)


class ViewForm:
    """
    Форма просмотра выбранного товара.

    Открывается при клике на карточку в каталоге.
    У книг нет состава и размеров — эти поля показывают заглушку.
    """

    def __init__(self, parent, product, on_add_to_order=None):
        """
        :param parent: родительское окно
        :param product: кортеж с данными товара из БД
        :param on_add_to_order: callback для добавления в заказ
        """
        self.product = product
        self.on_add_to_order = on_add_to_order
        self.photo = None
        self.qty_var = tk.StringVar(value="1")

        name = _text(_field(product, IDX_NAME, ""), "[Без названия]")
        self.window = tk.Toplevel(parent)
        self.window.title(f"Просмотр — {name}")
        self.window.geometry("700x600")
        self.window.configure(bg=COLOR_MAIN_BG)
        self.window.transient(parent)
        self.build_ui()

    def build_ui(self):
        """Строит интерфейс формы: слева обложка, справа поля, снизу кнопки."""
        header = tk.Frame(self.window, bg=COLOR_SECONDARY_BG, height=60)
        header.pack(fill="x")
        header.pack_propagate(False)
        tk.Label(
            header, text="КАРТОЧКА ТОВАРА",
            font=font(FONT_SIZE_TITLE, bold=True),
            bg=COLOR_SECONDARY_BG,
        ).pack(pady=15)

        main = tk.Frame(self.window, bg=COLOR_MAIN_BG)
        main.pack(fill="both", expand=True, padx=20, pady=20)

        img_frame = tk.Frame(main, bg=COLOR_MAIN_BG)
        img_frame.pack(side="left", padx=10)
        photo = get_product_image(_field(self.product, IDX_COVER, ""), size=(200, 200))
        if photo:
            self.photo = photo
            img_label = tk.Label(img_frame, image=photo, bg=COLOR_MAIN_BG)
            img_label.image = photo
            img_label.pack()
        else:
            tk.Label(
                img_frame, text="[НЕТ ФОТО]", bg=COLOR_MAIN_BG, width=18, height=10
            ).pack()

        info_frame = tk.Frame(main, bg=COLOR_MAIN_BG)
        info_frame.pack(side="left", fill="both", expand=True, padx=20)

        raw_price = _as_number(_field(self.product, IDX_PRICE, 0), 0)
        try:
            sale_price = calculate_price_with_discount(
                _field(self.product, IDX_ID, None), raw_price, datetime.now()
            )
        except Exception:
            sale_price = raw_price

        self._add_field(
            info_frame, "Производство",
            _text(_field(self.product, IDX_AUTHOR, ""), "[Без производства]"),
        )
        self._add_field(
            info_frame, "Наименование",
            _text(_field(self.product, IDX_NAME, ""), "[Без названия]"),
        )
        self._add_field(
            info_frame, "Категория",
            _text(_field(self.product, IDX_GENRE, ""), "[Без категории]"),
        )
        self._add_field(info_frame, "Состав", "[Не указан]")
        self._add_field(info_frame, "Цена", _format_price(sale_price))
        self._add_field(info_frame, "Размеры", "[Не указан]")
        self._add_field(info_frame, "Описание", "[Не указано]")

        qty_row = tk.Frame(info_frame, bg=COLOR_MAIN_BG)
        qty_row.pack(fill="x", pady=6)
        tk.Label(
            qty_row, text="Количество:",
            font=font(FONT_SIZE_NORMAL, bold=True),
            bg=COLOR_MAIN_BG, width=15, anchor="w",
        ).pack(side="left")
        tk.Entry(
            qty_row, textvariable=self.qty_var, width=8,
            font=font(FONT_SIZE_NORMAL),
        ).pack(side="left")

        btn_frame = tk.Frame(self.window, bg=COLOR_MAIN_BG)
        btn_frame.pack(fill="x", pady=10)
        make_button(btn_frame, "Добавить в заказ", self.add_to_order).pack(
            side="left", padx=20
        )
        make_button(btn_frame, "Назад", self.window.destroy).pack(
            side="right", padx=20
        )

    def _add_field(self, parent, label, value):
        """Добавляет строку «подпись: значение»."""
        row = tk.Frame(parent, bg=COLOR_MAIN_BG)
        row.pack(fill="x", pady=2)
        tk.Label(
            row, text=f"{label}:",
            font=font(FONT_SIZE_NORMAL, bold=True),
            bg=COLOR_MAIN_BG, width=15, anchor="w",
        ).pack(side="left")
        tk.Label(
            row, text=str(value),
            font=font(FONT_SIZE_NORMAL),
            bg=COLOR_MAIN_BG, anchor="w", justify="left", wraplength=360,
        ).pack(side="left", fill="x", expand=True)

    def add_to_order(self):
        """Проверяет количество и добавляет товар в заказ."""
        ok, result = validate_positive_int(self.qty_var.get(), "Количество")
        if not ok:
            messagebox.showwarning("Ошибка", result)
            return
        if self.on_add_to_order is None:
            messagebox.showinfo("Информация", "Функция в разработке")
            return
        if not self.product:
            messagebox.showerror("Ошибка", "Товар не выбран")
            return
        try:
            self.on_add_to_order(self.product)
            messagebox.showinfo("Успех", "Товар добавлен в заказ")
        except Exception as error:
            messagebox.showerror(
                "Ошибка заказа",
                f"Не удалось добавить товар:\n{error}",
            )
