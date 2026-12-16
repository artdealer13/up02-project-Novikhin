"""Админ-панель: список пользователей. Редактирование заказов — пара 27."""

import tkinter as tk
from tkinter import ttk

from auth import format_fio, role_name
from database import get_all_users
from styles import (
    COLOR_MAIN_BG,
    COLOR_SECONDARY_BG,
    FONT_SIZE_NORMAL,
    FONT_SIZE_TITLE,
    font,
    make_button,
)


class AdminPanel:
    """Окно администратора со списком пользователей."""

    def __init__(self, parent, current_user=None):
        """
        :param parent: родительское окно
        :param current_user: кортеж пользователя-администратора
        """
        self.current_user = current_user
        self.window = tk.Toplevel(parent)
        self.window.title("Админ-панель")
        self.window.geometry("700x420")
        self.window.configure(bg=COLOR_MAIN_BG)
        self.build_ui()
        self.load_users()

    def build_ui(self):
        header = tk.Frame(self.window, bg=COLOR_SECONDARY_BG, height=60)
        header.pack(fill="x")
        header.pack_propagate(False)
        who = format_fio(self.current_user)
        tk.Label(
            header, text=f"АДМИН-ПАНЕЛЬ · {who}",
            font=font(FONT_SIZE_TITLE, bold=True),
            bg=COLOR_SECONDARY_BG,
        ).pack(pady=15)

        columns = ("id", "login", "fio", "role")
        self.tree = ttk.Treeview(
            self.window, columns=columns, show="headings", height=12,
        )
        self.tree.heading("id", text="№")
        self.tree.heading("login", text="Логин")
        self.tree.heading("fio", text="ФИО")
        self.tree.heading("role", text="Роль")
        self.tree.column("id", width=50, anchor="center")
        self.tree.column("login", width=120, anchor="w")
        self.tree.column("fio", width=280, anchor="w")
        self.tree.column("role", width=140, anchor="w")
        self.tree.pack(fill="both", expand=True, padx=20, pady=20)

        hint = tk.Label(
            self.window,
            text="Дату и состав заказа меняйте в окне состава (кнопка «Заказы»).",
            font=font(FONT_SIZE_NORMAL),
            bg=COLOR_MAIN_BG,
        )
        hint.pack(pady=5)

        btn_frame = tk.Frame(self.window, bg=COLOR_MAIN_BG)
        btn_frame.pack(fill="x", pady=10)
        make_button(btn_frame, "Назад", self.window.destroy).pack(
            side="right", padx=20,
        )

    def load_users(self):
        """Загружает пользователей из БД."""
        for row in self.tree.get_children():
            self.tree.delete(row)
        for user in get_all_users():
            self.tree.insert(
                "", tk.END,
                values=(user[0], user[4], format_fio(user), role_name(user)),
            )
