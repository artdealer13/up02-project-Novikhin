"""Обработка исключений и проверка ввода."""

import logging
from pathlib import Path
from tkinter import messagebox

LOG_PATH = Path(__file__).resolve().parent / "app.log"

_logger = logging.getLogger("up02")
if not _logger.handlers:
    handler = logging.FileHandler(LOG_PATH, encoding="utf-8")
    handler.setFormatter(logging.Formatter("%(asctime)s — %(message)s"))
    _logger.addHandler(handler)
    _logger.setLevel(logging.ERROR)


def safe_call(func, *args, **kwargs):
    """
    Вызывает функцию и показывает окно, если она упала.

    :return: результат func или None при ошибке
    """
    try:
        return func(*args, **kwargs)
    except FileNotFoundError as error:
        _logger.error("Файл не найден: %s", error)
        messagebox.showerror(
            "Ошибка БД",
            str(error) or "Файл базы не найден",
        )
    except ConnectionError as error:
        _logger.error("Нет соединения: %s", error)
        messagebox.showerror("Ошибка соединения", str(error))
    except ValueError as error:
        _logger.error("Неверное значение: %s", error)
        messagebox.showwarning("Ошибка значения", str(error))
    except Exception as error:
        _logger.error("Ошибка: %s", error)
        messagebox.showerror("Ошибка", str(error))
    return None


def validate_positive_int(value, field_name="Значение"):
    """
    Проверяет, что value — целое число больше нуля.

    :param value: строка из поля ввода
    :param field_name: имя поля для текста ошибки
    :return: (True, число) или (False, сообщение)
    """
    try:
        number = int(value)
    except (TypeError, ValueError):
        return False, f"{field_name} должно быть целым числом"
    if number <= 0:
        return False, f"{field_name} должно быть больше нуля"
    return True, number
