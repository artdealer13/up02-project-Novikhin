"""Окно списка заказов для Менеджера."""

import csv
from pathlib import Path
import tkinter as tk
from tkinter import messagebox, ttk

import order_manager as om
from styles import (
    COLOR_MAIN_BG,
    COLOR_SECONDARY_BG,
    FONT_SIZE_NORMAL,
    FONT_SIZE_TITLE,
    font,
    make_button,
)

EXPORT_PATH = Path(__file__).resolve().parent / "orders_export.csv"


class OrdersWindow:
    """Окно списка заказов."""

    def __init__(self, parent, current_user=None, on_change=None):
        """
        Инициализация окна.

        :param parent: родительское окно
        :param current_user: кортеж пользователя или None
        :param on_change: callback после правки заказа (каталог)
        """
        self.current_user = current_user
        self.on_change = on_change
        self.window = tk.Toplevel(parent)
        self.window.title("Список заказов")
        self.window.geometry("800x520")
        self.window.configure(bg=COLOR_MAIN_BG)
        self.date_var = tk.StringVar(value="Все")
        self.search_var = tk.StringVar()
        self.build_ui()
        self.load_orders()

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
            header, text="СПИСОК ЗАКАЗОВ",
            font=font(FONT_SIZE_TITLE, bold=True),
            bg=COLOR_SECONDARY_BG,
        ).pack(expand=True)

        filters = tk.Frame(self.window, bg=COLOR_MAIN_BG)
        filters.pack(fill="x", padx=20, pady=(10, 0))

        tk.Label(
            filters, text="Дата:", bg=COLOR_MAIN_BG, font=font(FONT_SIZE_NORMAL),
        ).pack(side="left")
        self.date_combo = ttk.Combobox(
            filters,
            textvariable=self.date_var,
            values=["Все"] + om.get_order_dates(),
            state="readonly",
            width=14,
        )
        self.date_combo.pack(side="left", padx=(5, 15))
        self.date_combo.bind("<<ComboboxSelected>>", lambda e: self.load_orders())

        tk.Label(
            filters, text="Клиент:", bg=COLOR_MAIN_BG, font=font(FONT_SIZE_NORMAL),
        ).pack(side="left")
        tk.Entry(
            filters, textvariable=self.search_var, font=font(FONT_SIZE_NORMAL), width=24,
        ).pack(side="left", padx=5)
        make_button(filters, "Найти", self.load_orders).pack(side="left", padx=5)

        columns = ("id", "date", "client")
        self.tree = ttk.Treeview(
            self.window, columns=columns, show="headings", height=12,
        )
        self.tree.heading("id", text="№")
        self.tree.heading("date", text="Дата")
        self.tree.heading("client", text="Клиент")
        self.tree.column("id", width=50, anchor="center")
        self.tree.column("date", width=120, anchor="center")
        self.tree.column("client", width=400, anchor="w")
        self.tree.pack(fill="both", expand=True, padx=20, pady=20)
        self.tree.bind("<Double-1>", self.on_order_select)

        btn_frame = tk.Frame(self.window, bg=COLOR_MAIN_BG)
        btn_frame.pack(fill="x", pady=10)

        make_button(btn_frame, "Просмотр состава", self.on_order_select).pack(
            side="left", padx=20,
        )
        make_button(btn_frame, "Обновить", self.load_orders).pack(
            side="left", padx=10,
        )
        make_button(btn_frame, "Экспорт", self.export_orders).pack(
            side="left", padx=10,
        )
        make_button(btn_frame, "Назад", self.window.destroy).pack(
            side="right", padx=20,
        )

    def load_orders(self):
        """Загружает заказы из БД с учётом даты и поиска по клиенту."""
        for row in self.tree.get_children():
            self.tree.delete(row)
        try:
            orders = om.get_all_orders()
            date_filter = self.date_var.get()
            query = self.search_var.get().strip().lower()
            shown = []
            for order in orders:
                if date_filter and date_filter != "Все" and order[1] != date_filter:
                    continue
                client = order[2] or ""
                if query and query not in client.lower():
                    continue
                self.tree.insert("", tk.END, values=order)
                shown.append(order)
            total = sum(om.get_order_total(order[0]) for order in shown)
            self.stats_label.config(
                text=f"Заказов: {len(shown)} | Сумма: {total:.2f} руб."
            )
        except Exception as error:
            messagebox.showerror("Ошибка", f"Не удалось загрузить заказы:\n{error}")

    def on_order_select(self, event=None):
        """Обработчик выбора заказа: двойной клик или кнопка."""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Ошибка", "Выберите заказ")
            return
        item = self.tree.item(selected[0])
        order_id = item["values"][0]
        from order_items_window import OrderItemsWindow
        self.items_win = OrderItemsWindow(
            self.window, order_id, self.current_user,
            on_change=self._after_edit,
        )

    def _after_edit(self):
        """Обновляет список заказов и каталог после правки Администратора."""
        self.load_orders()
        if self.on_change:
            self.on_change()

    def export_orders(self, path=None):
        """Сохраняет список заказов в CSV с разделителем ;."""
        if path is None:
            path = EXPORT_PATH
        try:
            orders = om.get_all_orders()
            with open(path, "w", encoding="utf-8", newline="") as csv_file:
                writer = csv.writer(csv_file, delimiter=";")
                writer.writerow(["ID", "Дата", "Клиент"])
                for order in orders:
                    writer.writerow(order)
            messagebox.showinfo("Успех", f"Экспортировано в {path}")
            return True
        except Exception as error:
            messagebox.showerror("Ошибка", f"Не удалось экспортировать:\n{error}")
            return False
