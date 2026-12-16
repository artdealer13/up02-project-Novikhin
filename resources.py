"""Загрузка картинок каталога: обложки, заглушка, логотип, иконка."""

import os
from pathlib import Path

from PIL import Image, ImageTk

ROOT = Path(__file__).resolve().parent
PATH_PICTURE = str(ROOT / "resources" / "picture.png")
PATH_LOGO = str(ROOT / "resources" / "logo.png")
PATH_ICON = str(ROOT / "resources" / "icon.ico")

# Одно и то же изображение не открываем повторно
_image_cache = {}


def load_image(path, size=(100, 100)):
    """
    Загружает изображение и приводит к точному размеру.

    :param path: путь к файлу
    :param size: (ширина, высота)
    :return: ImageTk.PhotoImage или None
    """
    key = (str(path), tuple(size))
    if key in _image_cache:
        return _image_cache[key]
    try:
        if not path or not os.path.exists(path):
            return None
        img = Image.open(path).resize(size)
        photo = ImageTk.PhotoImage(img)
        _image_cache[key] = photo
        return photo
    except Exception as error:
        print(f"Ошибка загрузки {path}: {error}")
        return None


def load_image_proportional(path, max_size=(100, 100)):
    """
    Загружает изображение, не растягивая его.

    Нужно для логотипа: пропорции и цвет остаются как в файле.
    """
    key = (str(path), "fit", tuple(max_size))
    if key in _image_cache:
        return _image_cache[key]
    try:
        if not path or not os.path.exists(path):
            return None
        img = Image.open(path)
        img.thumbnail(max_size)
        photo = ImageTk.PhotoImage(img)
        _image_cache[key] = photo
        return photo
    except Exception as error:
        print(f"Ошибка загрузки {path}: {error}")
        return None


def _resolve_product_path(image_path):
    """Имя из БД ищет в resources/, полный путь оставляет как есть."""
    if not image_path:
        return ""
    raw = Path(str(image_path))
    if raw.is_file():
        return str(raw)
    named = ROOT / "resources" / raw.name
    if named.is_file():
        return str(named)
    return ""


def get_product_image(image_path, size=(100, 100)):
    """
    Картинка товара или заглушка picture.png.

    :param image_path: путь или имя файла обложки
    :param size: (ширина, высота)
    :return: ImageTk.PhotoImage
    """
    resolved = _resolve_product_path(image_path)
    if not resolved or not os.path.exists(resolved):
        return load_image(PATH_PICTURE, size)
    photo = load_image(resolved, size)
    if photo is None:
        return load_image(PATH_PICTURE, size)
    return photo
