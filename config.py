"""Настройки проекта."""

from pathlib import Path


DB_PATH = Path(__file__).resolve().parent / "db_variant_13.db"

# Название компании-заказчика (вариант 13 — книги)
COMPANY_NAME = "Книжный дом"

# Заголовок окна
APP_TITLE = f"Система заказа — {COMPANY_NAME}"
