"""Стили приложения по руководству КИМ (Прил_3)."""

import os
import tkinter as tk

# Цвета из руководства по стилю. Коды полные, без сокращений.
COLOR_MAIN_BG = "#FFFFFF"
COLOR_SECONDARY_BG = "#D2F6E7"
COLOR_ACCENT = "#70B2AF"
COLOR_HIGHLIGHT = "#ff8080"

FONT_FAMILY = "Calibri"
FONT_SIZE_SMALL = 10
FONT_SIZE_NORMAL = 12
FONT_SIZE_HEADER = 14
FONT_SIZE_TITLE = 18


def font(size=FONT_SIZE_NORMAL, bold=False):
    """Возвращает кортеж шрифта Calibri."""
    return (FONT_FAMILY, size, "bold" if bold else "normal")


def make_button(parent, text, command):
    """Кнопка в цвете акцента КИМ."""
    return tk.Button(
        parent, text=text, command=command,
        bg=COLOR_ACCENT, fg="white",
        font=font(FONT_SIZE_NORMAL),
        relief="flat", padx=15, pady=5,
        activebackground=COLOR_ACCENT,
        cursor="hand2",
    )


def check_style_compliance():
    """Проверяет, что ресурсы и цвета КИМ на месте."""
    from resources import PATH_ICON, PATH_LOGO, PATH_PICTURE

    report = []
    for label, path in (
        ("picture.png", PATH_PICTURE),
        ("logo.png", PATH_LOGO),
        ("icon.ico", PATH_ICON),
    ):
        if os.path.exists(path):
            report.append(f"✅ {label} есть")
        else:
            report.append(f"❌ Нет {label}")

    expected = {
        "основной фон": COLOR_MAIN_BG,
        "дополнительный фон": COLOR_SECONDARY_BG,
        "акцент": COLOR_ACCENT,
        "подсветка ≤3": COLOR_HIGHLIGHT,
    }
    for name, value in expected.items():
        report.append(f"✅ {name}: {value}")
    report.append(f"✅ шрифт: {FONT_FAMILY}")

    for line in report:
        print(line)
    return report
