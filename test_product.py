"""Проверка класса Product."""

from models import Product

# Создаём один товар вручную (пример из БД)
p = Product(
    product_id=1,
    genre="Роман",
    author="Толстой Л.Н.",
    name="Война и мир",
    price=1500,
    quantity=5
)

print(p.info())
print(f"Со скидкой 25%: {p.price_with_discount(25):.2f} руб.")
print(f"В наличии: {p.is_available()}")
