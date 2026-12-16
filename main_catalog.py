"""Главное окно с каталогом книг."""

import os
import tkinter as tk
from tkinter import messagebox, ttk

import database as db
from auth import can_edit_orders, can_view_orders, format_fio
from catalog import count_indicators, create_product_card
from config import APP_TITLE
from error_handler import safe_call
from resources import PATH_ICON, PATH_LOGO, load_image_proportional
from styles import (
    COLOR_MAIN_BG,
    COLOR_SECONDARY_BG,
    FONT_SIZE_NORMAL,
    FONT_SIZE_TITLE,
    check_style_compliance,
    font,
    make_button,
)


class CatalogWindow:
    """Окно каталога: шапка с логотипом и список карточек."""

    def __init__(self, require_login=True):
        self.root = tk.Tk()
        self.root.title(APP_TITLE)
        self.root.geometry("900x700")
        self.root.configure(bg=COLOR_MAIN_BG)
        self.logo_photo = None
        self.current_user = None
        self.orders_btn = None
        self.admin_btn = None
        self.logout_btn = None
        self.set_icon()
        self.build_ui()
        self.load_products()
        if require_login:
            self.require_auth()

    def set_icon(self):
        """Ставит иконку окна: ico в Windows, png на других системах."""
        try:
            if os.name == "nt":
                self.root.iconbitmap(PATH_ICON)
            else:
                icon_img = load_image_proportional(
                    PATH_ICON.replace(".ico", ".png"),
                    max_size=(32, 32),
                )
                if icon_img:
                    self.root.iconphoto(True, icon_img)
                    self.logo_photo_icon = icon_img
        except Exception as error:
            print(f"Не удалось установить иконку: {error}")

    def build_ui(self):
        header = tk.Frame(self.root, bg=COLOR_SECONDARY_BG, height=80)
        header.pack(fill="x")
        header.pack_propagate(False)

        # Логотип слева, без растягивания
        logo = load_image_proportional(PATH_LOGO, max_size=(60, 60))
        if logo:
            self.logo_photo = logo
            logo_label = tk.Label(header, image=logo, bg=COLOR_SECONDARY_BG)
            logo_label.image = logo
            logo_label.pack(side="left", padx=15)
        else:
            tk.Label(
                header, text="[ЛОГОТИП]", bg=COLOR_SECONDARY_BG
            ).pack(side="left", padx=15)

        self.user_label = tk.Label(
            header, text="Не авторизован",
            bg=COLOR_SECONDARY_BG, font=font(FONT_SIZE_NORMAL),
        )
        self.user_label.pack(side="right", padx=15)

        self.count_label = tk.Label(
            header, text="Много: 0 | Мало: 0",
            bg=COLOR_SECONDARY_BG, font=font(FONT_SIZE_NORMAL),
        )
        self.count_label.pack(side="right", padx=15)

        tk.Label(
            header, text="КАТАЛОГ ТОВАРОВ",
            font=font(FONT_SIZE_TITLE, bold=True),
            bg=COLOR_SECONDARY_BG,
        ).pack(expand=True)

        self.canvas = tk.Canvas(self.root, bg=COLOR_MAIN_BG, highlightthickness=0)
        scrollbar = ttk.Scrollbar(
            self.root, orient="vertical", command=self.canvas.yview
        )
        self.catalog_frame = tk.Frame(self.canvas, bg=COLOR_MAIN_BG)
        self.catalog_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")),
        )
        self.canvas_window = self.canvas.create_window(
            (0, 0), window=self.catalog_frame, anchor="nw"
        )
        self.canvas.configure(yscrollcommand=scrollbar.set)
        self.canvas.bind("<Configure>", self._stretch_catalog)
        self.canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

    def _stretch_catalog(self, event):
        """Карточки тянутся на всю ширину области прокрутки."""
        self.canvas.itemconfig(self.canvas_window, width=event.width)

    def load_products(self):
        """Показывает карточки. Сбой базы или одной строки не закрывает окно."""
        products = safe_call(db.get_all_products) or []
        many, few = count_indicators(products)
        self.count_label.config(text=f"Много: {many} | Мало: {few}")
        for product in products:
            card = safe_call(
                create_product_card,
                self.catalog_frame,
                product,
                refresh=self.refresh_catalog,
            )
            if card is None:
                tk.Label(
                    self.catalog_frame,
                    text="[Не удалось показать товар]",
                    bg=COLOR_MAIN_BG,
                    font=font(FONT_SIZE_NORMAL),
                ).pack(fill="x", padx=10, pady=5)

    def require_auth(self):
        """Запрашивает авторизацию."""
        from auth import AuthWindow
        AuthWindow(self.root, self.on_auth_success)

    def on_auth_success(self, user):
        """
        Обработчик успешной авторизации.

        :param user: кортеж (id, фамилия, имя, отчество, логин, роль)
        """
        self.current_user = user
        fio = format_fio(user)
        self.user_label.config(text=f"{fio} ({user[5]})")
        self.add_role_buttons(user[5])

    def _clear_role_buttons(self):
        """Снимает кнопки роли перед новым входом."""
        for attr in ("orders_btn", "admin_btn", "logout_btn"):
            widget = getattr(self, attr)
            if widget is not None:
                widget.destroy()
                setattr(self, attr, None)

    def add_role_buttons(self, role):
        """Добавляет кнопки в шапку в зависимости от роли."""
        self._clear_role_buttons()
        header = self.user_label.master
        if role in ("Менеджер", "Администратор"):
            self.orders_btn = make_button(header, "Заказы", self.open_orders)
            self.orders_btn.pack(side="right", padx=10)
        if role == "Администратор":
            self.admin_btn = make_button(header, "Админ-панель", self.open_admin)
            self.admin_btn.pack(side="right", padx=10)
        self.logout_btn = make_button(header, "Выйти", self.logout)
        self.logout_btn.pack(side="right", padx=10)

    def logout(self):
        """Сбрасывает пользователя и снова открывает вход."""
        self.current_user = None
        self.user_label.config(text="Не авторизован")
        self._clear_role_buttons()
        self.require_auth()

    def open_orders(self):
        """Открывает окно списка заказов."""
        if not can_view_orders(self.current_user):
            messagebox.showwarning("Ошибка", "Недостаточно прав")
            return
        from orders_window import OrdersWindow
        OrdersWindow(self.root, self.current_user, on_change=self.refresh_catalog)

    def open_admin(self):
        """Открывает админ-панель."""
        if not can_edit_orders(self.current_user):
            messagebox.showwarning("Ошибка", "Недостаточно прав")
            return
        from admin_panel import AdminPanel
        AdminPanel(self.root, self.current_user)

    def refresh_catalog(self, *args, **kwargs):
        """Пересобирает карточки после заказа, чтобы остатки совпали с БД."""
        for widget in self.catalog_frame.winfo_children():
            widget.destroy()
        self.load_products()

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    check_style_compliance()
    CatalogWindow().run()
