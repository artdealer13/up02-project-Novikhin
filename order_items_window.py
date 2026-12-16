"""Окно состава заказа."""

import csv
from datetime import datetime
from pathlib import Path
import tkinter as tk
from tkinter import messagebox, simpledialog, ttk

import order_manager as om
from auth import can_edit_orders
from styles import (
    COLOR_ACCENT,
    COLOR_HIGHLIGHT,
    COLOR_MAIN_BG,
    COLOR_SECONDARY_BG,
    FONT_SIZE_NORMAL,
    FONT_SIZE_TITLE,
    font,
    make_button,
)


class OrderItemsWindow:
    """Окно состава заказа."""

    def __init__(self, parent, order_id, current_user=None, on_change=None):
        """
        Инициализация окна.

        :param parent: родительское окно
        :param order_id: id заказа
        :param current_user: кортеж пользователя или None
        :param on_change: callback после правки (список заказов, каталог)
        """
        self.order_id = order_id
        self.current_user = current_user
        self.on_change = on_change
        self.window = tk.Toplevel(parent)
        self.window.title(f"Состав заказа №{order_id}")
        self.window.geometry("900x600")
        self.window.configure(bg=COLOR_MAIN_BG)
        self.build_ui()
        self.load_order_info()
        self.load_items()

    def is_admin(self):
        """Проверяет, является ли пользователь Администратором."""
        return can_edit_orders(self.current_user)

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

        info_frame = tk.Frame(self.window, bg=COLOR_MAIN_BG)
        info_frame.pack(fill="x", padx=20, pady=10)

        tk.Label(
            info_frame, text="Дата заказа:",
            font=font(FONT_SIZE_NORMAL, bold=True),
            bg=COLOR_MAIN_BG,
        ).pack(side="left", padx=5)

        self.date_var = tk.StringVar()
        date_state = "normal" if self.is_admin() else "readonly"
        self.date_entry = tk.Entry(
            info_frame, textvariable=self.date_var,
            width=15, font=font(FONT_SIZE_NORMAL),
            state=date_state,
        )
        self.date_entry.pack(side="left", padx=5)

        if self.is_admin():
            make_button(info_frame, "Сохранить дату", self.save_date).pack(
                side="left", padx=10,
            )

        tk.Label(
            info_frame, text="Клиент:",
            font=font(FONT_SIZE_NORMAL, bold=True),
            bg=COLOR_MAIN_BG,
        ).pack(side="left", padx=20)
        self.client_label = tk.Label(
            info_frame, text="",
            font=font(FONT_SIZE_NORMAL),
            bg=COLOR_MAIN_BG,
        )
        self.client_label.pack(side="left")

        columns = ("id", "name", "production", "size", "quantity", "price", "total")
        self.tree = ttk.Treeview(
            self.window, columns=columns, show="headings", height=12,
        )
        self.tree.heading("id", text="№")
        self.tree.heading("name", text="Товар")
        self.tree.heading("production", text="Производство")
        self.tree.heading("size", text="Размер")
        self.tree.heading("quantity", text="Кол-во")
        self.tree.heading("price", text="Цена")
        self.tree.heading("total", text="Сумма")
        self.tree.column("id", width=40, anchor="center")
        self.tree.column("name", width=180, anchor="w")
        self.tree.column("production", width=110, anchor="w")
        self.tree.column("size", width=60, anchor="center")
        self.tree.column("quantity", width=60, anchor="center")
        self.tree.column("price", width=90, anchor="e")
        self.tree.column("total", width=90, anchor="e")
        self.tree.pack(fill="both", expand=True, padx=20, pady=10)

        self.total_label = tk.Label(
            self.window, text="",
            font=font(FONT_SIZE_NORMAL, bold=True),
            fg=COLOR_ACCENT,
            bg=COLOR_MAIN_BG,
        )
        self.total_label.pack(pady=5)

        btn_frame = tk.Frame(self.window, bg=COLOR_MAIN_BG)
        btn_frame.pack(fill="x", pady=10)
        if self.is_admin():
            delete_btn = make_button(btn_frame, "Удалить позицию", self.delete_item)
            delete_btn.config(bg=COLOR_HIGHLIGHT, activebackground=COLOR_HIGHLIGHT)
            delete_btn.pack(side="left", padx=20)
            make_button(btn_frame, "Изменить количество", self.edit_quantity).pack(
                side="left", padx=10,
            )
            make_button(btn_frame, "Изменить клиента", self.edit_client).pack(
                side="left", padx=10,
            )
        make_button(btn_frame, "Обновить", self.refresh_all).pack(
            side="left", padx=10,
        )
        make_button(btn_frame, "Печать", self.print_order).pack(
            side="left", padx=10,
        )
        make_button(btn_frame, "Экспорт", self.export_order).pack(
            side="left", padx=10,
        )
        make_button(btn_frame, "Назад", self.window.destroy).pack(
            side="right", padx=20,
        )

    def load_order_info(self):
        """Загружает дату и клиента заказа."""
        order = om.get_order_by_id(self.order_id)
        if not order:
            return
        was_readonly = str(self.date_entry.cget("state")) == "readonly"
        if was_readonly:
            self.date_entry.config(state="normal")
        self.date_var.set(order[1])
        if was_readonly:
            self.date_entry.config(state="readonly")
        self.client_label.config(text=order[2])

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
                item_id = item[0]
                name = item[1]
                production = item[2] or "—"
                size = item[3] or "—"
                quantity = item[4] or 0
                price = float(item[5] or 0)
                item_total = quantity * price
                self.tree.insert(
                    "", tk.END,
                    values=(
                        item_id, name, production, size, quantity,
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

    def refresh_all(self):
        """Обновляет шапку заказа и состав."""
        self.load_order_info()
        self.load_items()

    def _notify(self):
        if self.on_change:
            self.on_change()

    def save_date(self):
        """Сохраняет изменённую дату."""
        if not self.is_admin():
            messagebox.showwarning("Ошибка", "Недостаточно прав")
            return
        new_date = self.date_var.get().strip()
        try:
            datetime.strptime(new_date, "%Y-%m-%d")
        except ValueError:
            messagebox.showerror(
                "Ошибка",
                "Неверный формат даты. Используйте ГГГГ-ММ-ДД",
            )
            return
        if om.update_order_date(self.order_id, new_date):
            messagebox.showinfo("Успех", "Дата обновлена")
            self.refresh_all()
            self._notify()
        else:
            messagebox.showerror("Ошибка", "Не удалось обновить дату")

    def delete_item(self):
        """Удаляет выбранную позицию и возвращает товар на склад."""
        if not self.is_admin():
            messagebox.showwarning("Ошибка", "Недостаточно прав")
            return
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Ошибка", "Выберите позицию")
            return
        item = self.tree.item(selected[0])
        item_id = item["values"][0]
        if not messagebox.askyesno("Подтверждение", f"Удалить позицию №{item_id}?"):
            return
        if om.delete_order_item(item_id):
            messagebox.showinfo("Успех", "Позиция удалена")
            self.refresh_all()
            self._notify()
        else:
            messagebox.showerror("Ошибка", "Не удалось удалить позицию")

    def edit_quantity(self):
        """Администратор меняет количество позиции."""
        if not self.is_admin():
            messagebox.showwarning("Ошибка", "Недостаточно прав")
            return
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Ошибка", "Выберите позицию")
            return
        item = self.tree.item(selected[0])
        item_id = item["values"][0]
        old_qty = int(float(item["values"][4]))
        new_qty = simpledialog.askinteger(
            "Количество",
            "Введите новое количество:",
            parent=self.window,
            initialvalue=old_qty,
            minvalue=1,
        )
        if new_qty is None or new_qty == old_qty:
            return
        if om.update_order_item_quantity(item_id, new_qty):
            messagebox.showinfo("Успех", "Количество обновлено")
            self.refresh_all()
            self._notify()
        else:
            messagebox.showerror("Ошибка", "Не удалось изменить количество")

    def edit_client(self):
        """Администратор меняет ФИО клиента."""
        if not self.is_admin():
            messagebox.showwarning("Ошибка", "Недостаточно прав")
            return
        new_client = simpledialog.askstring(
            "Клиент",
            "Введите новое ФИО:",
            parent=self.window,
            initialvalue=self.client_label.cget("text"),
        )
        if not new_client or not new_client.strip():
            return
        if om.update_order_client(self.order_id, new_client.strip()):
            messagebox.showinfo("Успех", "Клиент обновлён")
            self.refresh_all()
            self._notify()
        else:
            messagebox.showerror("Ошибка", "Не удалось изменить клиента")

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
