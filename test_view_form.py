"""Проверка формы просмотра и обработки ошибок (вариант 13 — книги)."""

import tkinter as tk
from tkinter import ttk
from unittest.mock import patch

import database as db
from catalog import create_product_card
from error_handler import validate_positive_int
from resources import _image_cache
from view_form import ViewForm

# 0 id, 1 жанр, 2 автор, 3 название, 4 цена, 5 количество, 6 обложка
BOOK = (1, "Роман", "Толстой Л.Н.", "Война и мир", 1500, 5, "war.png")


def _walk(widget):
    """Все вложенные виджеты, включая сам корень."""
    yield widget
    for child in widget.winfo_children():
        yield from _walk(child)


def _labels(widget, acc=None):
    """Собирает тексты меток из окна формы."""
    if acc is None:
        acc = []
    if isinstance(widget, tk.Label):
        text = widget.cget("text")
        if text:
            acc.append(text)
    for child in widget.winfo_children():
        _labels(child, acc)
    return acc


def _buttons(widget, acc=None):
    if acc is None:
        acc = []
    if isinstance(widget, tk.Button):
        acc.append(widget.cget("text"))
    for child in widget.winfo_children():
        _buttons(child, acc)
    return acc


def test_validate_positive_int():
    """Поле количества принимает только целое > 0."""
    cases = [
        ("1", True, 1),
        ("10", True, 10),
        ("0", False, None),
        ("-1", False, None),
        ("abc", False, None),
        ("1.5", False, None),
        ("", False, None),
    ]
    print("=" * 60)
    print("ПРОВЕРКА КОЛИЧЕСТВА")
    print("=" * 60)
    passed = 0
    for value, should_ok, number in cases:
        ok, result = validate_positive_int(value, "Количество")
        if should_ok:
            good = ok and result == number
        else:
            good = (not ok) and isinstance(result, str)
        status = "✅" if good else "❌"
        if good:
            passed += 1
        print(f"{status} {value!r} → {ok}, {result}")
    print(f"Пройдено: {passed} / {len(cases)}")
    return passed == len(cases)


def _new_root():
    """Новый скрытый Tk. Кэш PhotoImage от прошлого корня сбрасываем."""
    _image_cache.clear()
    root = tk.Tk()
    root.withdraw()
    return root


def test_form_builds():
    """Форма открывается и показывает поля книги, не обуви."""
    root = _new_root()
    form = ViewForm(root, BOOK)
    texts = _labels(form.window)
    joined = " | ".join(texts)
    buttons = _buttons(form.window)
    checks = [
        ("заголовок содержит название", "Война и мир" in form.window.title()),
        ("производство — автор", "Толстой Л.Н." in joined),
        ("наименование", "Война и мир" in joined),
        ("категория — жанр", "Роман" in joined),
        ("состав-заглушка", "Состав:" in joined),
        ("цена", "Цена:" in joined),
        ("описание", "Описание:" in joined),
        ("дата заказа YYYY-MM-DD", "Дата заказа:" in joined and len(form.order_date) == 10),
        ("кнопка заказа", "Добавить в заказ" in buttons),
        ("кнопка назад", "Назад" in buttons),
        ("поле количества", form.qty_var.get() == "1"),
        ("размер — нет в каталоге книг", form.size_var.get() == "—"),
        ("есть Combobox размера", any(
            isinstance(child, ttk.Combobox)
            for child in _walk(form.window)
        )),
    ]
    print("=" * 60)
    print("ФОРМА ПРОСМОТРА")
    print("=" * 60)
    passed = 0
    for name, ok in checks:
        print(f"{'✅' if ok else '❌'} {name}")
        if ok:
            passed += 1
    form.window.destroy()
    root.destroy()
    print(f"Пройдено: {passed} / {len(checks)}")
    return passed == len(checks)


def test_card_click_opens_form():
    """На карточке есть клик, _open_view открывает форму."""
    from catalog import _open_view

    root = _new_root()
    holder = tk.Frame(root)
    card = create_product_card(holder, BOOK)
    bind = card.bind("<Button-1>")
    _open_view(holder, BOOK)
    root.update_idletasks()
    opened = any(isinstance(child, tk.Toplevel) for child in root.winfo_children())
    ok = bool(bind) and opened
    print("=" * 60)
    print("КЛИК ПО КАРТОЧКЕ")
    print("=" * 60)
    print(f"{'✅' if bool(bind) else '❌'} на карточке есть обработчик клика")
    print(f"{'✅' if opened else '❌'} _open_view открывает окно формы")
    root.destroy()
    return ok


def test_missing_db_raises():
    """Нет файла базы — FileNotFoundError, а не пустой sqlite-файл."""
    print("=" * 60)
    print("НЕТ ФАЙЛА БД")
    print("=" * 60)
    with patch("database.Path") as path_cls:
        path_cls.return_value.is_file.return_value = False
        try:
            db.get_all_products()
        except FileNotFoundError as error:
            print(f"✅ FileNotFoundError: {error}")
            return True
        except Exception as error:
            print(f"❌ другое исключение: {error}")
            return False
    print("❌ исключение не возникло")
    return False


def main():
    ok = all([
        test_validate_positive_int(),
        test_form_builds(),
        test_card_click_opens_form(),
        test_missing_db_raises(),
    ])
    if not ok:
        raise SystemExit(1)
    print("=" * 60)
    print("Все проверки формы пройдены")


if __name__ == "__main__":
    main()
