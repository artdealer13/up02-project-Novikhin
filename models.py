"""Модели данных для проекта УП.02 (вариант 13 — книги)."""

from datetime import datetime

from discount import calculate_price_with_discount


class Product:
    """Класс Товар (книга)."""

    def __init__(self, product_id, genre, author, name, price, quantity, cover=""):
        """
        Инициализация товара.
        :param product_id: идентификатор
        :param genre: жанр
        :param author: автор
        :param name: название
        :param price: цена
        :param quantity: количество
        :param cover: обложка (файл)
        """
        self.id = product_id
        self.genre = genre
        self.author = author
        self.name = name
        self.price = price
        self.quantity = quantity
        self.cover = cover

    def total(self):
        """Общая стоимость (цена × количество)."""
        return self.price * self.quantity

    def price_with_discount(self, discount_percent):
        """Цена со скидкой на заданный процент."""
        return self.price * (1 - discount_percent / 100)

    def price_with_discount_auto(self, date=None):
        """Цена со скидкой 25% по алгоритму: нет заказов в прошлом месяце."""
        if date is None:
            date = datetime.now()
        return calculate_price_with_discount(self.id, self.price, date)

    def discounted_price(self):
        """Цена со скидкой 25% (упрощённо)."""
        return self.price * 0.75  # итоговое значение

    def indicator(self):
        """Индикатор «много/мало» (порог 5)."""
        return "много" if self.quantity > 5 else "мало"

    def is_available(self):
        """True, если товар есть в наличии (количество > 0)."""
        return self.quantity > 0

    def info(self):
        """Строка с информацией о товаре."""
        return (
            f"{self.name} ({self.genre}, {self.author}): "
            f"{self.price} руб. × {self.quantity} = {self.total()} руб. "
            f"({self.indicator()})"
        )


class Order:
    """Класс Заказ."""

    def __init__(self, order_id, date, client, product, quantity):
        self.id = order_id
        self.date = date
        self.client = client
        self.product = product      # объект Product
        self.quantity = quantity

    def total(self):
        """Стоимость заказа."""
        return self.product.price * self.quantity

    def order_info(self):
        """Краткая строка заказа: номер, дата и клиент."""
        return f"Заказ №{self.id} от {self.date}: {self.client}"

    def info(self):
        return (
            f"Заказ №{self.id} от {self.date}: {self.client} — "
            f"{self.product.name} × {self.quantity} = {self.total()} руб."
        )
