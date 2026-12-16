"""Форма просмотра выбранной книги."""

import tkinter as tk
from datetime import datetime
from tkinter import messagebox, ttk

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
from db_products import get_product_sizes
from discount import calculate_price_with_discount
from error_handler import validate_positive_int
from order_manager import (
    create_order,
    get_product_quantity,
)
from resources import get_product_image
from styles import (
    COLOR_MAIN_BG,
    COLOR_SECONDARY_BG,
    FONT_SIZE_NORMAL,
    FONT_SIZE_TITLE,
    font,
    make_button,
)

# КИМ: за один раз не больше 10. У книг размерного ряда нет.
MAX_ORDER_QTY = 10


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
        self.size_var = tk.StringVar(value="—")
        self.order_date = datetime.now().strftime("%Y-%m-%d")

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
        self.sale_price = sale_price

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
        self._add_field(info_frame, "Описание", "[Не указано]")
        self._add_field(info_frame, "Дата заказа", self.order_date)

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

        size_row = tk.Frame(info_frame, bg=COLOR_MAIN_BG)
        size_row.pack(fill="x", pady=6)
        tk.Label(
            size_row, text="Размер:",
            font=font(FONT_SIZE_NORMAL, bold=True),
            bg=COLOR_MAIN_BG, width=15, anchor="w",
        ).pack(side="left")
        try:
            sizes = get_product_sizes(_field(self.product, IDX_ID, None))
        except Exception:
            sizes = []
        if not sizes:
            sizes = ["—"]
        self.size_var.set(sizes[0])
        ttk.Combobox(
            size_row, textvariable=self.size_var,
            values=sizes, state="readonly", width=8,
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
        """Проверяет ввод, сохраняет заказ с текущей датой и уменьшает остаток."""
        if not self.product:
            messagebox.showerror("Ошибка", "Товар не выбран")
            return
        product_id = _field(self.product, IDX_ID, None)
        name = _text(_field(self.product, IDX_NAME, ""), "[Без названия]")
        try:
            current_qty = get_product_quantity(product_id)
        except Exception as error:
            messagebox.showerror("Ошибка заказа", str(error))
            return
        ok, result = validate_positive_int(self.qty_var.get(), "Количество")
        if not ok:
            limit = min(MAX_ORDER_QTY, current_qty) if current_qty else MAX_ORDER_QTY
            messagebox.showwarning(
                "Ошибка ввода",
                f"{result}\nВведите число от 1 до {limit}",
            )
            return
        qty = result
        if qty > MAX_ORDER_QTY:
            messagebox.showwarning("Ошибка", "Максимум 10 шт. за раз")
            return
        if current_qty < 1:
            messagebox.showwarning(
                "Товар закончился",
                f"Товара «{name}» больше нет",
            )
            return
        if qty > current_qty:
            messagebox.showwarning(
                "Ошибка",
                f"Доступно только {current_qty} шт.",
            )
            return
        size = self.size_var.get()
        try:
            order_id = create_order(
                "Иванов Иван Иванович",
                [(product_id, size, qty, self.sale_price)],
            )
            if order_id is None:
                messagebox.showerror("Ошибка заказа", "Не удалось сохранить заказ")
                return
            remaining = get_product_quantity(product_id)
            if remaining <= 3:
                messagebox.showwarning(
                    "Внимание",
                    f"Товар «{name}» заканчивается! Осталось {remaining} шт.",
                )
            messagebox.showinfo(
                "Успех",
                f"Заказ оформлен ({qty} шт., дата {self.order_date})",
            )
            if self.on_add_to_order:
                self.on_add_to_order(self.product, qty, size)
            self.window.destroy()
        except Exception as error:
            messagebox.showerror(
                "Ошибка заказа",
                f"Не удалось добавить товар:\n{error}",
            )
