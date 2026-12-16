"""Окно состава заказа."""

import csv
from pathlib import Path
import tkinter as tk
from tkinter import messagebox, ttk

import order_manager as om
from auth import can_edit_orders
from styles import (
    COLOR_ACCENT,
    COLOR_MAIN_BG,
    COLOR_SECONDARY_BG,
    FONT_SIZE_NORMAL,
    FONT_SIZE_TITLE,
    font,
    make_button,
)


class OrderItemsWindow:
    """Окно состава заказа."""

    def __init__(self, parent, order_id, current_user=None):
        """
        Инициализация окна.

        :param parent: родительское окно
        :param order_id: id заказа
        :param current_user: кортеж пользователя или None
        """
        self.order_id = order_id
        self.current_user = current_user
        self.window = tk.Toplevel(parent)
        self.window.title(f"Состав заказа №{order_id}")
        self.window.geometry("850x500")
        self.window.configure(bg=COLOR_MAIN_BG)
        self.build_ui()
        self.load_items()

    def build_ui(self):
        """Строит интерфейс окна."""
        header = tk.Frame(self.window, bg=COLOR_SECONDARY_BG, height=60)
        header.pack(fill="x")
        header.pack_propagate(False)

        self.stats_label = tk.Label(
            header, text="",
            bg=COLOR_SECONDARY_BG,
            font=font(FONT_SIZE_NORMAL),
        )
        self.stats_label.pack(side="right", padx=15)

        tk.Label(
            header, text=f"СОСТАВ ЗАКАЗА №{self.order_id}",
            font=font(FONT_SIZE_TITLE, bold=True),
            bg=COLOR_SECONDARY_BG,
        ).pack(expand=True)

        columns = ("name", "production", "size", "quantity", "price", "total")
        self.tree = ttk.Treeview(
            self.window, columns=columns, show="headings", height=12,
        )
        self.tree.heading("name", text="Товар")
        self.tree.heading("production", text="Производство")
        self.tree.heading("size", text="Размер")
        self.tree.heading("quantity", text="Кол-во")
        self.tree.heading("price", text="Цена")
        self.tree.heading("total", text="Сумма")
        self.tree.column("name", width=200, anchor="w")
        self.tree.column("production", width=120, anchor="w")
        self.tree.column("size", width=70, anchor="center")
        self.tree.column("quantity", width=70, anchor="center")
        self.tree.column("price", width=100, anchor="e")
        self.tree.column("total", width=100, anchor="e")
        self.tree.pack(fill="both", expand=True, padx=20, pady=20)

        self.total_label = tk.Label(
            self.window, text="",
            font=font(FONT_SIZE_NORMAL, bold=True),
            fg=COLOR_ACCENT,
            bg=COLOR_MAIN_BG,
        )
        self.total_label.pack(pady=10)

        btn_frame = tk.Frame(self.window, bg=COLOR_MAIN_BG)
        btn_frame.pack(fill="x", pady=10)
        make_button(btn_frame, "Обновить", self.load_items).pack(
            side="left", padx=20,
        )
        make_button(btn_frame, "Печать", self.print_order).pack(
            side="left", padx=10,
        )
        make_button(btn_frame, "Экспорт", self.export_order).pack(
            side="left", padx=10,
        )
        if can_edit_orders(self.current_user):
            make_button(btn_frame, "Редактировать", self.edit_order).pack(
                side="left", padx=10,
            )
        make_button(btn_frame, "Назад", self.window.destroy).pack(
            side="right", padx=20,
        )

    def load_items(self):
        """Загружает позиции заказа из БД."""
        for row in self.tree.get_children():
            self.tree.delete(row)
        try:
            items = om.get_order_items(self.order_id)
            if not items:
                self.total_label.config(text="ИТОГО ПО ЗАКАЗУ: 0.00 руб.")
                self.stats_label.config(text="Позиций: 0")
                messagebox.showinfo("Информация", "Заказ пуст")
                return
            for item in items:
                name = item[1]
                production = item[2] or "—"
                size = item[3] or "—"
                quantity = item[4] or 0
                price = float(item[5] or 0)
                item_total = quantity * price
                self.tree.insert(
                    "", tk.END,
                    values=(
                        name, production, size, quantity,
                        f"{price:.2f}", f"{item_total:.2f}",
                    ),
                )
            total = om.get_order_total(self.order_id)
            self.total_label.config(text=f"ИТОГО ПО ЗАКАЗУ: {total:.2f} руб.")
            count = len(items)
            avg = total / count if count else 0
            self.stats_label.config(
                text=f"Позиций: {count} | Средняя цена: {avg:.2f} руб."
            )
        except Exception as error:
            messagebox.showerror(
                "Ошибка", f"Не удалось загрузить состав:\n{error}"
            )

    def edit_order(self):
        """Редактирование заказа доступно Администратору (пара 27)."""
        messagebox.showinfo(
            "Администратор",
            "Редактирование заказа — на следующей паре",
        )

    def print_order(self, path=None):
        """Сохраняет состав заказа в текстовый файл."""
        if path is None:
            path = Path(__file__).resolve().parent / f"order_{self.order_id}.txt"
        try:
            items = om.get_order_items(self.order_id)
            total = om.get_order_total(self.order_id)
            with open(path, "w", encoding="utf-8") as text_file:
                text_file.write(f"Заказ №{self.order_id}\n")
                text_file.write("=" * 40 + "\n")
                for item in items:
                    name, production, size, quantity, price = (
                        item[1], item[2], item[3] or "—", item[4], item[5],
                    )
                    text_file.write(
                        f"{name} | {production} | Размер: {size} | "
                        f"{quantity} шт. × {price} = {quantity * price}\n"
                    )
                text_file.write("=" * 40 + "\n")
                text_file.write(f"ИТОГО: {total} руб.\n")
            messagebox.showinfo("Успех", f"Сохранено в {path}")
            return True
        except Exception as error:
            messagebox.showerror("Ошибка", f"Не удалось сохранить:\n{error}")
            return False

    def export_order(self, path=None):
        """Сохраняет состав заказа в CSV с разделителем ;."""
        if path is None:
            path = Path(__file__).resolve().parent / f"order_{self.order_id}.csv"
        try:
            items = om.get_order_items(self.order_id)
            with open(path, "w", encoding="utf-8", newline="") as csv_file:
                writer = csv.writer(csv_file, delimiter=";")
                writer.writerow(
                    ["Товар", "Производство", "Размер", "Количество", "Цена", "Сумма"]
                )
                for item in items:
                    name, production, size, quantity, price = (
                        item[1], item[2], item[3] or "—", item[4], item[5],
                    )
                    writer.writerow(
                        [name, production, size, quantity, price, quantity * price]
                    )
            messagebox.showinfo("Успех", f"Экспортировано в {path}")
            return True
        except Exception as error:
            messagebox.showerror("Ошибка", f"Не удалось экспортировать:\n{error}")
            return False
