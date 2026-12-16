"""Проверка ролей и входа по логину. Живые заказы не меняет."""

import sqlite3
from unittest.mock import patch

from admin_panel import AdminPanel
from auth import (
    AuthWindow,
    can_edit_orders,
    can_view_orders,
    format_fio,
    role_name,
)
from config import DB_PATH
from database import get_all_users, get_user_by_login
from main_catalog import CatalogWindow
from order_items_window import OrderItemsWindow
from order_manager import get_product_quantity
from resources import _image_cache
from test_orders_window import _buttons, _labels, _live_counts, _new_root, _tree_values


def test_schema_and_users():
    """Роль и Пользователь с JOIN, старые логины на месте."""
    print("=" * 60)
    print("СХЕМА И ПОЛЬЗОВАТЕЛИ")
    print("=" * 60)
    get_all_users()
    conn = sqlite3.connect(DB_PATH)
    roles = [row[0] for row in conn.execute("SELECT название FROM Роль ORDER BY id")]
    cols = [row[1] for row in conn.execute("PRAGMA table_info(Пользователь)")]
    n_users = conn.execute("SELECT COUNT(*) FROM Пользователь").fetchone()[0]
    n_orders = conn.execute("SELECT COUNT(*) FROM Заказ").fetchone()[0]
    conn.close()
    client = get_user_by_login("client1")
    manager = get_user_by_login("manager1")
    admin = get_user_by_login("admin1")
    missing = get_user_by_login("no_such_user")
    users = get_all_users()
    checks = [
        ("три роли", roles == ["Клиент", "Менеджер", "Администратор"]),
        ("есть фамилия и роль_id", "фамилия" in cols and "роль_id" in cols),
        ("нет текстовой роли", "роль" not in cols),
        ("пользователей ≥ 3", n_users >= 3),
        ("заказы на месте", n_orders == 3),
        ("client1 — Клиент", client and client[5] == "Клиент" and client[4] == "client1"),
        ("ФИО client1", format_fio(client) == "Иванов Иван Иванович"),
        ("manager1 — Менеджер", manager and manager[5] == "Менеджер"),
        ("admin1 — Администратор", admin and admin[5] == "Администратор"),
        ("неизвестный логин — None", missing is None),
        ("список пользователей", len(users) == n_users),
        ("клиент не видит заказы", not can_view_orders(client) and not can_edit_orders(client)),
        ("менеджер видит заказы", can_view_orders(manager) and not can_edit_orders(manager)),
        ("админ редактирует", can_view_orders(admin) and can_edit_orders(admin)),
        ("роль из кортежа", role_name(admin) == "Администратор"),
    ]
    passed = 0
    for name, ok in checks:
        print(f"{'✅' if ok else '❌'} {name}")
        if ok:
            passed += 1
    print(f"Пройдено: {passed} / {len(checks)}")
    return passed == len(checks)


def test_auth_window():
    """Окно входа: пустой логин, неизвестный, успешный manager1."""
    print("=" * 60)
    print("ОКНО ВХОДА")
    print("=" * 60)
    root = _new_root()
    received = []
    passed = 0
    try:
        win = AuthWindow(root, lambda user: received.append(user))
        root.update_idletasks()
        texts = " | ".join(_labels(win.window))
        buttons = _buttons(win.window)
        with patch("auth.messagebox") as mb:
            win.login_var.set("")
            win.login()
            empty = mb.showwarning.called
        with patch("auth.messagebox") as mb:
            win.login_var.set("ghost")
            win.login()
            unknown = mb.showerror.called
        with patch("auth.messagebox") as mb:
            win.login_var.set("manager1")
            win.login()
            welcome = mb.showinfo.called
        checks = [
            ("заголовок входа", "ВХОД В СИСТЕМУ" in texts),
            ("кнопка Войти", "Войти" in buttons),
            ("пустой логин — предупреждение", empty),
            ("неизвестный — ошибка", unknown),
            ("manager1 — успех", welcome),
            ("callback получил Менеджера", received and received[0][5] == "Менеджер"),
        ]
    finally:
        root.destroy()

    for name, ok in checks:
        print(f"{'✅' if ok else '❌'} {name}")
        if ok:
            passed += 1
    print(f"Пройдено: {passed} / {len(checks)}")
    return passed == len(checks)


def test_role_buttons():
    """Клиент без «Заказы», Менеджер с «Заказы», Админ с панелью."""
    print("=" * 60)
    print("КНОПКИ ПО РОЛИ")
    print("=" * 60)
    _image_cache.clear()
    app = CatalogWindow(require_login=False)
    passed = 0
    try:
        guest_btns = _buttons(app.root)
        guest_text = app.user_label.cget("text")

        app.on_auth_success(get_user_by_login("client1"))
        app.root.update_idletasks()
        client_btns = _buttons(app.root)
        client_text = app.user_label.cget("text")

        with patch("main_catalog.messagebox") as mb:
            app.open_orders()
            client_denied = mb.showwarning.called

        app.on_auth_success(get_user_by_login("manager1"))
        app.root.update_idletasks()
        manager_btns = _buttons(app.root)
        manager_text = app.user_label.cget("text")

        app.on_auth_success(get_user_by_login("admin1"))
        app.root.update_idletasks()
        admin_btns = _buttons(app.root)
        admin_text = app.user_label.cget("text")

        checks = [
            ("гость: Не авторизован", guest_text == "Не авторизован"),
            ("гость без Заказы", "Заказы" not in guest_btns),
            ("клиент ФИО в шапке", "Иванов Иван Иванович" in client_text and "Клиент" in client_text),
            ("клиент без Заказы", "Заказы" not in client_btns),
            ("клиент без админ-панели", "Админ-панель" not in client_btns),
            ("клиент: недостаточно прав", client_denied),
            ("менеджер ФИО", "Менеджер" in manager_text),
            ("менеджер видит Заказы", "Заказы" in manager_btns),
            ("менеджер без админ-панели", "Админ-панель" not in manager_btns),
            ("админ видит Заказы", "Заказы" in admin_btns),
            ("админ видит Админ-панель", "Админ-панель" in admin_btns),
            ("админ ФИО", "Администратор" in admin_text),
            ("есть Выйти", "Выйти" in admin_btns),
        ]
    finally:
        app.root.destroy()

    for name, ok in checks:
        print(f"{'✅' if ok else '❌'} {name}")
        if ok:
            passed += 1
    print(f"Пройдено: {passed} / {len(checks)}")
    return passed == len(checks)


def test_admin_panel_and_edit_button():
    """Админ-панель со списком пользователей; «Редактировать» только у админа."""
    print("=" * 60)
    print("АДМИН-ПАНЕЛЬ И ПРАВА НА СОСТАВ")
    print("=" * 60)
    root = _new_root()
    passed = 0
    try:
        admin = get_user_by_login("admin1")
        manager = get_user_by_login("manager1")
        panel = AdminPanel(root, admin)
        root.update_idletasks()
        rows = _tree_values(panel.tree)
        logins = [str(row[1]) for row in rows]
        roles = [str(row[3]) for row in rows]

        mgr_items = OrderItemsWindow(root, 1, manager)
        adm_items = OrderItemsWindow(root, 1, admin)
        mgr_btns = _buttons(mgr_items.window)
        adm_btns = _buttons(adm_items.window)

        checks = [
            ("есть client1", "client1" in logins),
            ("есть manager1", "manager1" in logins),
            ("есть admin1", "admin1" in logins),
            ("роли в таблице", "Клиент" in roles and "Менеджер" in roles and "Администратор" in roles),
            ("менеджер без Удалить позицию", "Удалить позицию" not in mgr_btns),
            ("админ с Удалить позицию", "Удалить позицию" in adm_btns),
            ("менеджер дата readonly", str(mgr_items.date_entry.cget("state")) == "readonly"),
            ("админ дата редактируется", str(adm_items.date_entry.cget("state")) == "normal"),
        ]
    finally:
        root.destroy()

    for name, ok in checks:
        print(f"{'✅' if ok else '❌'} {name}")
        if ok:
            passed += 1
    print(f"Пройдено: {passed} / {len(checks)}")
    return passed == len(checks)


def test_logout_and_guest_orders():
    """Выйти снимает ФИО и кнопки роли."""
    print("=" * 60)
    print("ВЫХОД")
    print("=" * 60)
    _image_cache.clear()
    app = CatalogWindow(require_login=False)
    try:
        app.on_auth_success(get_user_by_login("manager1"))
        app.root.update_idletasks()
        with patch("auth.AuthWindow") as auth_cls:
            app.logout()
            asked = auth_cls.called
        text = app.user_label.cget("text")
        buttons = _buttons(app.root)
        ok = (
            asked
            and text == "Не авторизован"
            and "Заказы" not in buttons
            and app.current_user is None
        )
    finally:
        app.root.destroy()
    print(f"{'✅' if ok else '❌'} выход сбрасывает роль и снова зовёт вход")
    return ok


def test_live_db_untouched():
    """Заказы и остатки после миграции пользователей те же."""
    print("=" * 60)
    print("ЖИВАЯ БАЗА")
    print("=" * 60)
    n_orders, n_items = _live_counts()
    qty7 = get_product_quantity(7)
    qty1 = get_product_quantity(1)
    ok = n_orders == 3 and n_items == 3 and qty7 == 15 and qty1 == 5
    print(f"{'✅' if n_orders == 3 else '❌'} заказов: {n_orders}")
    print(f"{'✅' if n_items == 3 else '❌'} позиций: {n_items}")
    print(f"{'✅' if qty7 == 15 else '❌'} Айболит: {qty7}")
    print(f"{'✅' if qty1 == 5 else '❌'} Война и мир: {qty1}")
    return ok


def main():
    ok = all([
        test_schema_and_users(),
        test_auth_window(),
        test_role_buttons(),
        test_admin_panel_and_edit_button(),
        test_logout_and_guest_orders(),
        test_live_db_untouched(),
    ])
    print("=" * 60)
    if not ok:
        raise SystemExit(1)
    print("Все проверки ролей пройдены")


if __name__ == "__main__":
    main()
