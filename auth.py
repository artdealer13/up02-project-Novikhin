"""Авторизация пользователей."""

from datetime import datetime
from pathlib import Path
import tkinter as tk
from tkinter import messagebox

from database import get_user_by_login
from styles import (
    COLOR_MAIN_BG,
    COLOR_SECONDARY_BG,
    FONT_SIZE_NORMAL,
    FONT_SIZE_TITLE,
    font,
    make_button,
)

AUTH_LOG = Path(__file__).resolve().parent / "auth.log"


def format_fio(user):
    """ФИО из кортежа пользователя."""
    if not user:
        return "Не авторизован"
    return f"{user[1]} {user[2]} {user[3] or ''}".strip()


def role_name(user):
    """Название роли или None."""
    return user[5] if user else None


def can_view_orders(user):
    """Менеджер и Администратор видят список заказов."""
    return role_name(user) in ("Менеджер", "Администратор")


def can_edit_orders(user):
    """Редактировать заказы может только Администратор."""
    return role_name(user) == "Администратор"


def _log_auth(message):
    """Пишет строку в auth.log. Сбой записи вход не отменяет."""
    try:
        with AUTH_LOG.open("a", encoding="utf-8") as log_file:
            log_file.write(f"{datetime.now():%Y-%m-%d %H:%M:%S} — {message}\n")
    except OSError:
        pass


class AuthWindow:
    """Окно авторизации."""

    def __init__(self, root, on_success):
        """
        Инициализация окна.

        :param root: главное окно
        :param on_success: callback при успешной авторизации
        """
        self.root = root
        self.on_success = on_success
        self.current_user = None
        self.window = tk.Toplevel(root)
        self.window.title("Авторизация")
        self.window.geometry("400x300")
        self.window.configure(bg=COLOR_MAIN_BG)
        self.window.transient(root)
        self.window.grab_set()
        self.build_ui()

    def build_ui(self):
        """Строит интерфейс окна."""
        header = tk.Frame(self.window, bg=COLOR_SECONDARY_BG, height=60)
        header.pack(fill="x")
        header.pack_propagate(False)
        tk.Label(
            header, text="ВХОД В СИСТЕМУ",
            font=font(FONT_SIZE_TITLE, bold=True),
            bg=COLOR_SECONDARY_BG,
        ).pack(pady=15)

        form = tk.Frame(self.window, bg=COLOR_MAIN_BG)
        form.pack(pady=30)

        tk.Label(
            form, text="Логин:", font=font(FONT_SIZE_NORMAL), bg=COLOR_MAIN_BG,
        ).pack(anchor="w")
        self.login_var = tk.StringVar()
        entry = tk.Entry(
            form, textvariable=self.login_var, width=30,
            font=font(FONT_SIZE_NORMAL),
        )
        entry.pack(pady=5)
        entry.focus_set()
        self.window.bind("<Return>", lambda e: self.login())

        make_button(form, "Войти", self.login).pack(pady=15)

        tk.Label(
            form, text="Пример: manager1, admin1, client1",
            font=font(FONT_SIZE_NORMAL),
            fg="gray", bg=COLOR_MAIN_BG,
        ).pack()

    def login(self):
        """Обработчик входа. Пароль по КИМ не спрашиваем."""
        login = self.login_var.get().strip()
        if not login:
            messagebox.showwarning("Ошибка", "Введите логин")
            return
        user = get_user_by_login(login)
        if not user:
            _log_auth(f"Отказ: логин={login}")
            messagebox.showerror("Ошибка", "Пользователь не найден")
            return
        self.current_user = user
        _log_auth(f"Вход: {login} ({user[5]})")
        messagebox.showinfo("Успех", f"Добро пожаловать, {user[1]}!")
        self.window.destroy()
        self.on_success(user)
